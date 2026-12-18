
import re
from typing import Any

from app.models import Product
from app.services.pricing import calculate_price_intelligence


def normalize_product_name(value: str | None) -> str:
    """Normalize a product name for comparison."""
    if not value:
        return ""

    value = value.lower()
    value = re.sub(r"\b\d+\s*(gb|tb)\b", "", value)
    value = re.sub(r"[^a-z0-9]+", " ", value)

    return " ".join(value.split())


def find_alternatives(
    product: Product,
    products: list[Product],
    listings: list[Any],
    limit: int = 3,
) -> dict[str, Any]:
    """
    Find alternative products in the same category.

    Alternatives are ranked using specification similarity and
    verified marketplace price availability. No unsupported
    product-quality claims are made.
    """

    if limit < 1:
        return {
            "product_id": product.product_id,
            "alternatives": [],
            "message": "The alternative limit must be at least 1.",
        }

    if not product.category:
        return {
            "product_id": product.product_id,
            "alternatives": [],
            "message": "The product category is unavailable.",
        }

    source_name = normalize_product_name(product.title)
    source_brand = (product.brand or "").strip().lower()

    candidates = []

    for candidate in products:
        if candidate.product_id == product.product_id:
            continue

        if (candidate.category or "").strip().lower() != (
            product.category or ""
        ).strip().lower():
            continue

        # Avoid suggesting another storage/RAM variant of the
        # same product as a completely different alternative.
        candidate_name = normalize_product_name(candidate.title)
        candidate_brand = (candidate.brand or "").strip().lower()

        if (
            candidate_brand == source_brand
            and candidate_name == source_name
        ):
            continue

        candidate_listings = [
            listing
            for listing in listings
            if listing.product_id == candidate.product_id
        ]

        price_data = calculate_price_intelligence(
            candidate,
            candidate_listings,
        )

        source_attributes = product.attributes or {}
        candidate_attributes = candidate.attributes or {}

        shared_specifications = {}
        differing_specifications = {}

        for key, source_value in source_attributes.items():
            if key not in candidate_attributes:
                continue

            candidate_value = candidate_attributes[key]

            if str(source_value).strip().lower() == str(
                candidate_value
            ).strip().lower():
                shared_specifications[key] = source_value
            else:
                differing_specifications[key] = {
                    "current_product": source_value,
                    "alternative": candidate_value,
                }

        reasons = [
            f"Belongs to the same category: {product.category}."
        ]

        if shared_specifications:
            reasons.append(
                f"Shares {len(shared_specifications)} product specifications."
            )

        if price_data.get("status") == "success":
            reasons.append(
                "Has verified, in-stock marketplace pricing available."
            )
        else:
            reasons.append(
                "Verified marketplace pricing is currently unavailable."
            )

        candidates.append({
            "product_id": candidate.product_id,
            "title": candidate.title,
            "brand": candidate.brand,
            "category": candidate.category,
            "attributes": candidate_attributes,
            "shared_specifications": shared_specifications,
            "differing_specifications": differing_specifications,
            "price_status": price_data.get("status"),
            "lowest_price": price_data.get("lowest_price"),
            "currency": price_data.get("currency"),
            "best_offer": price_data.get("best_offer"),
            "reasons": reasons,
        })

    # Prefer candidates with verified prices, then those sharing
    # more specifications with the original product.
    candidates.sort(
        key=lambda item: (
            item["price_status"] == "success",
            len(item["shared_specifications"]),
        ),
        reverse=True,
    )

    selected = candidates[:limit]

    return {
        "product_id": product.product_id,
        "alternative_count": len(selected),
        "alternatives": selected,
        "message": (
            "Alternatives are ranked using specification similarity "
            "and verified price availability, not an overall product "
            "quality score."
        ),
    }
