
import hashlib
import re
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any

import httpx

from app.config import (
    QUICKCOMMERCE_API_KEY,
    QUICKCOMMERCE_BASE_URL,
    QUICKCOMMERCE_LATITUDE,
    QUICKCOMMERCE_LONGITUDE,
    QUICKCOMMERCE_TIMEOUT,
)
from app.models import (
    Product,
    MarketplaceListing,
    Marketplace,
    AvailabilityStatus,
)
from app.providers.base import BaseProductProvider


class QuickCommerceProviderError(Exception):
    """Raised when QuickCommerceAPI cannot provide usable results."""


class QuickCommerceProductProvider(BaseProductProvider):
    """Live product search provider powered by QuickCommerceAPI."""

    name = "quickcommerce"
    is_live = True

    PLATFORMS = {
        "amazon": Marketplace.AMAZON,
        "flipkart": Marketplace.FLIPKART,
        "tatacliq": Marketplace.TATA_CLIQ,
        "tata_cliq": Marketplace.TATA_CLIQ,
        "tata cliq": Marketplace.TATA_CLIQ,
    }

    COLORS = {
        "black", "white", "blue", "green", "red", "yellow",
        "silver", "gold", "grey", "gray", "violet", "purple",
        "pink", "orange", "graphite", "onyx", "navy",
        "titanium", "mint", "cream", "beige", "lavender",
    }

    def __init__(self):
        self.api_key = QUICKCOMMERCE_API_KEY
        self.base_url = QUICKCOMMERCE_BASE_URL.rstrip("/")
        self.latitude = QUICKCOMMERCE_LATITUDE
        self.longitude = QUICKCOMMERCE_LONGITUDE
        self.timeout = QUICKCOMMERCE_TIMEOUT

    @staticmethod
    def _safe_decimal(value: Any) -> Decimal | None:
        if value is None or value == "":
            return None

        try:
            amount = Decimal(str(value).replace(",", "").strip())

            if not amount.is_finite() or amount <= 0:
                return None

            return amount

        except (InvalidOperation, ValueError, TypeError):
            return None

    @staticmethod
    def _safe_text(value: Any) -> str:
        if value is None:
            return ""

        return str(value).strip()

    @staticmethod
    def _stable_id(prefix: str, value: str) -> str:
        digest = hashlib.sha256(
            value.encode("utf-8")
        ).hexdigest()[:16]

        return f"{prefix}_{digest}"

    @staticmethod
    def _category_from_text(text: str) -> str:
        value = text.lower()

        if any(word in value for word in [
            "phone", "smartphone", "iphone", "galaxy"
        ]):
            return "Smartphones"

        if any(word in value for word in [
            "headphone", "earphone", "earbud", "headset"
        ]):
            return "Headphones"

        if any(word in value for word in [
            "laptop", "notebook"
        ]):
            return "Laptops"

        if any(word in value for word in [
            "watch", "smartwatch"
        ]):
            return "Wearables"

        return "Other"

    @staticmethod
    def _extract_ram(title: str, quantity: str) -> str | None:
        match = re.search(
            r"\b(\d+)\s*gb\s*ram\b|\bram\s*(\d+)\s*gb\b",
            title,
            re.IGNORECASE,
        )

        if not match and re.search(r"\bram\b", quantity, re.IGNORECASE):
            match = re.search(
                r"\b(\d+)\s*gb\s*ram\b|\bram\s*(\d+)\s*gb\b",
                quantity,
                re.IGNORECASE,
            )

        if not match:
            return None

        return f"{match.group(1) or match.group(2)}GB"

    @staticmethod
    def _extract_storage(title: str) -> str | None:
        candidates = list(re.finditer(
            r"\b(\d+(?:\.\d+)?)\s*(gb|tb)\b",
            title,
            re.IGNORECASE,
        ))

        valid_candidates = []

        for candidate in candidates:
            after = title[candidate.end():]

            # Ignore RAM capacity, e.g. "8GB RAM".
            if re.match(r"\s*ram\b", after, re.IGNORECASE):
                continue

            valid_candidates.append(candidate)

        if not valid_candidates:
            return None

        # The last non-RAM capacity represents storage.
        selected = valid_candidates[-1]

        return (
            f"{selected.group(1)}"
            f"{selected.group(2).upper()}"
        )

    @classmethod
    def _canonical_title(
        cls,
        title: str,
        brand: str | None,
    ) -> str:
        """Normalize marketplace titles for product grouping."""

        value = title.lower()

        # Preserve plus variants, such as S24+.
        value = value.replace("+", " plus ")

        # Remove color and variant details inside parentheses.
        value = re.sub(r"\([^)]*\)", " ", value)

        # Remove RAM and storage capacities.
        value = re.sub(
            r"\b\d+(?:\.\d+)?\s*(?:gb|tb)\b",
            " ",
            value,
        )

        value = re.sub(r"\b(?:ram|storage)\b", " ", value)

        # Remove network and generic product descriptors.
        value = re.sub(
            r"\b(?:5g|4g|lte|smartphone|mobile phone)\b",
            " ",
            value,
        )

        # Remove chipset descriptors that differ between listings.
        value = re.sub(
            r"\bsnapdragon(?:\s+\d+)?(?:\s+gen\s+\d+)?\b",
            " ",
            value,
        )

        value = re.sub(
            r"\bexynos\s+\d+\b",
            " ",
            value,
        )

        # Remove common color names.
        color_pattern = (
            r"\b(?:"
            + "|".join(sorted(cls.COLORS))
            + r")\b"
        )

        value = re.sub(color_pattern, " ", value)

        # Brand is stored separately.
        if brand:
            value = re.sub(
                re.escape(brand.lower()),
                " ",
                value,
            )

        value = re.sub(r"[^a-z0-9]+", " ", value)

        return " ".join(value.split())

    @staticmethod
    def _extract_platform_results(
        payload: dict[str, Any],
    ) -> list[tuple[str, dict[str, Any]]]:

        data = payload.get("data") or {}

        if not isinstance(data, dict):
            return []

        results = data.get("results") or {}
        extracted = []

        if isinstance(results, dict):
            for platform_name, items in results.items():
                if not isinstance(items, list):
                    continue

                for item in items:
                    if isinstance(item, dict):
                        extracted.append((platform_name, item))

        elif isinstance(results, list):
            for item in results:
                if not isinstance(item, dict):
                    continue

                platform_name = (
                    item.get("platform")
                    or item.get("platform_name")
                    or ""
                )

                if isinstance(platform_name, dict):
                    platform_name = platform_name.get("name") or ""

                extracted.append((platform_name, item))

        return extracted

    @staticmethod
    def _availability(
        item: dict[str, Any],
    ) -> AvailabilityStatus:

        available = item.get("available")
        inventory = item.get("inventory")

        if available is False:
            return AvailabilityStatus.OUT_OF_STOCK

        if isinstance(inventory, (int, float)) and inventory <= 0:
            return AvailabilityStatus.OUT_OF_STOCK

        if available is True:
            return AvailabilityStatus.IN_STOCK

        if isinstance(inventory, (int, float)) and inventory > 0:
            return AvailabilityStatus.IN_STOCK

        return AvailabilityStatus.UNKNOWN

    def _normalize_results(
        self,
        raw_results: list[tuple[str, dict[str, Any]]],
    ) -> tuple[list[Product], list[MarketplaceListing]]:

        products_by_key: dict[str, Product] = {}
        listings: list[MarketplaceListing] = []

        for platform_name, item in raw_results:

            platform_key = (
                self._safe_text(platform_name)
                .lower()
                .replace(" ", "")
            )

            marketplace = self.PLATFORMS.get(platform_key)

            if marketplace is None:
                marketplace = self.PLATFORMS.get(
                    self._safe_text(platform_name).lower()
                )

            if marketplace is None:
                continue

            title = (
                self._safe_text(item.get("name"))
                or self._safe_text(item.get("title"))
            )

            if not title:
                continue

            brand = self._safe_text(item.get("brand")) or None
            quantity = self._safe_text(item.get("quantity"))

            ram = self._extract_ram(title, quantity)
            storage = self._extract_storage(title)

            price = self._safe_decimal(item.get("offer_price"))

            attributes = {}

            if ram:
                attributes["ram"] = ram

            if storage:
                attributes["storage"] = storage

            if item.get("rating") is not None:
                attributes["marketplace_rating"] = item["rating"]

            if item.get("rating_count") is not None:
                attributes["rating_count"] = item["rating_count"]

            # Group equivalent titles while preserving meaningful variants.
            canonical_title = self._canonical_title(title, brand)

            group_key = "|".join([
                (brand or "").lower(),
                canonical_title or title.lower(),
                (ram or "").lower(),
                (storage or "").lower(),
            ])

            product_id = self._stable_id(
                "qc_product",
                group_key,
            )

            if product_id not in products_by_key:
                variant_parts = []

                if ram:
                    variant_parts.append(f"{ram} RAM")

                if storage:
                    variant_parts.append(storage)

                products_by_key[product_id] = Product(
                    product_id=product_id,
                    title=title,
                    brand=brand,
                    category=self._category_from_text(title),
                    attributes=attributes,
                    variant=" / ".join(variant_parts) or None,
                )

            provider_id = self._safe_text(item.get("id"))

            listing_identity = (
                f"{marketplace.value}|{provider_id}"
                if provider_id
                else (
                    f"{marketplace.value}|{title}|"
                    f"{self._safe_text(item.get('deeplink'))}"
                )
            )

            listing_id = self._stable_id(
                "qc_listing",
                listing_identity,
            )

            listing = MarketplaceListing(
                listing_id=listing_id,
                product_id=product_id,
                marketplace=marketplace,
                title=title,
                product_url=self._safe_text(item.get("deeplink")),
                seller=(
                    self._safe_text(item.get("seller"))
                    or marketplace.value
                ),
                price=price,
                currency=(
                    self._safe_text(item.get("currency")).upper()
                    or "INR"
                ),
                availability=self._availability(item),
                last_updated=datetime.now(timezone.utc),
            )

            listings.append(listing)

        return list(products_by_key.values()), listings

    async def search_products(
        self,
        query: str,
    ) -> tuple[list[Product], list[MarketplaceListing]]:

        if not self.api_key:
            raise QuickCommerceProviderError(
                "QuickCommerceAPI key is not configured."
            )

        query = query.strip()

        if not query:
            return [], []

        url = f"{self.base_url}/v1/groupsearch"

        headers = {
            "X-API-Key": self.api_key,
        }

        params = {
            "q": query,
            "lat": self.latitude,
            "lon": self.longitude,
            "platforms": "Amazon,Flipkart,TataCliq",
        }

        try:
            async with httpx.AsyncClient(
                timeout=self.timeout
            ) as client:

                response = await client.get(
                    url,
                    headers=headers,
                    params=params,
                )

                response.raise_for_status()
                payload = response.json()

        except httpx.TimeoutException as error:
            raise QuickCommerceProviderError(
                "QuickCommerceAPI request timed out."
            ) from error

        except httpx.HTTPStatusError as error:
            status_code = error.response.status_code

            if status_code == 401:
                message = "QuickCommerceAPI rejected the API key."

            elif status_code == 402:
                message = (
                    "QuickCommerceAPI credits are exhausted. "
                    "No paid usage will be attempted."
                )

            elif status_code == 429:
                message = "QuickCommerceAPI rate limit reached."

            else:
                message = (
                    f"QuickCommerceAPI returned HTTP {status_code}."
                )

            raise QuickCommerceProviderError(message) from error

        except httpx.RequestError as error:
            raise QuickCommerceProviderError(
                "Could not connect to QuickCommerceAPI."
            ) from error

        except ValueError as error:
            raise QuickCommerceProviderError(
                "QuickCommerceAPI returned invalid JSON."
            ) from error

        if not isinstance(payload, dict):
            raise QuickCommerceProviderError(
                "QuickCommerceAPI returned an unexpected response."
            )

        if payload.get("status") not in (None, "success"):
            raise QuickCommerceProviderError(
                "QuickCommerceAPI reported an unsuccessful search."
            )

        raw_results = self._extract_platform_results(payload)

        return self._normalize_results(raw_results)

    async def get_status(self) -> dict[str, Any]:
        return {
            "provider": self.name,
            "available": bool(self.api_key),
            "is_live": True,
            "mode": "live",
            "platforms": [
                "amazon",
                "flipkart",
                "tata_cliq",
            ],
            "credits_checked": False,
            "message": (
                "API key configured."
                if self.api_key
                else "QuickCommerceAPI key is missing."
            ),
        }
