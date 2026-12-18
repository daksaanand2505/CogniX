
import json
from pathlib import Path

from app.models import (
    Product,
    MarketplaceListing,
    AvailabilityStatus,
    Marketplace,
)


DATA_FILE = Path(__file__).parent / "sample_products.json"


def load_sample_data():
    """Load and validate local sample products and marketplace listings."""

    with DATA_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    products = []
    listings = []

    for item in data["products"]:
        product = Product(
            product_id=item["product_id"],
            title=item["title"],
            brand=item.get("brand"),
            model_number=item.get("model_number"),
            category=item["category"],
            variant=item.get("variant"),
            attributes=item.get("attributes", {}),
        )

        products.append(product)

        for listing_data in item.get("listings", []):
            listing = MarketplaceListing(
                listing_id=listing_data["listing_id"],
                product_id=item["product_id"],
                marketplace=Marketplace(listing_data["marketplace"]),
                title=listing_data["title"],
                product_url=listing_data["product_url"],
                seller=listing_data.get("seller"),
                price=listing_data.get("price"),
                availability=AvailabilityStatus(
                    listing_data.get("availability", "unknown")
                ),
                match_status="exact",
            )

            listings.append(listing)

    return products, listings


def get_sample_data_status():
    """Return information about the local dataset."""

    products, listings = load_sample_data()

    return {
        "mode": "sample",
        "product_count": len(products),
        "listing_count": len(listings),
        "marketplaces": sorted({
            listing.marketplace.value for listing in listings
        }),
    }
