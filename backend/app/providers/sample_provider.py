
from typing import Any

from app.data.sample_loader import load_sample_data, get_sample_data_status
from app.models import Product, MarketplaceListing
from app.providers.base import BaseProductProvider


class SampleProductProvider(BaseProductProvider):
    """Offline product provider using CogniX's local sample dataset."""

    name = "local_sample"
    is_live = False

    async def search_products(
        self,
        query: str,
    ) -> tuple[list[Product], list[MarketplaceListing]]:

        query = query.strip().lower()

        if not query:
            return [], []

        all_products, all_listings = load_sample_data()

        matched_products = [
            product
            for product in all_products
            if query in " ".join([
                product.title or "",
                product.brand or "",
                product.model_number or "",
                product.category or "",
                product.variant or "",
                str(product.attributes),
            ]).lower()
        ]

        matched_ids = {
            product.product_id for product in matched_products
        }

        matched_listings = [
            listing
            for listing in all_listings
            if listing.product_id in matched_ids
        ]

        return matched_products, matched_listings

    async def get_status(self) -> dict[str, Any]:
        status = get_sample_data_status()

        return {
            "provider": self.name,
            "available": True,
            "is_live": False,
            **status,
        }
