
from statistics import mean, median
from decimal import Decimal, InvalidOperation
from typing import Any

from app.models import Product, MarketplaceListing
from app.services.matching import match_listing_to_product


def calculate_price_intelligence(
    product: Product,
    listings: list[MarketplaceListing],
) -> dict[str, Any]:
    """
    Analyze verified marketplace offers for a canonical product.

    Only exact, in-stock listings with valid positive prices
    are included in the comparison.
    """

    eligible_offers = []
    excluded_offers = []

    for listing in listings:

        if listing.product_id != product.product_id:
            continue

        match_result = match_listing_to_product(product, listing)

        if match_result["status"] != "exact":
            excluded_offers.append({
                "listing_id": listing.listing_id,
                "reason": "Product match is not exact.",
            })
            continue

        availability = getattr(
            listing.availability,
            "value",
            listing.availability,
        )

        if availability != "in_stock":
            excluded_offers.append({
                "listing_id": listing.listing_id,
                "reason": "Product is not in stock.",
            })
            continue

        try:
            price = Decimal(str(listing.price))

            if not price.is_finite() or price <= 0:
                raise ValueError("Invalid price")

        except (InvalidOperation, ValueError, TypeError):
            excluded_offers.append({
                "listing_id": listing.listing_id,
                "reason": "Price is missing or invalid.",
            })
            continue

        eligible_offers.append({
            "listing_id": listing.listing_id,
            "marketplace": listing.marketplace.value,
            "title": listing.title,
            "seller": listing.seller,
            "price": price,
            "currency": listing.currency,
            "product_url": listing.product_url,
        })

    if not eligible_offers:
        return {
            "product_id": product.product_id,
            "status": "insufficient_data",
            "offer_count": 0,
            "offers": [],
            "excluded_offers": excluded_offers,
            "message": "No verified, in-stock offers with valid prices.",
        }

    prices = [offer["price"] for offer in eligible_offers]

    best_offer = min(
        eligible_offers,
        key=lambda offer: offer["price"],
    )

    currencies = {offer["currency"] for offer in eligible_offers}

    if len(currencies) != 1:
        return {
            "product_id": product.product_id,
            "status": "mixed_currencies",
            "offer_count": len(eligible_offers),
            "offers": eligible_offers,
            "excluded_offers": excluded_offers,
            "message": "Currency conversion is required before comparison.",
        }

    currency = next(iter(currencies))

    return {
        "product_id": product.product_id,
        "status": "success",
        "currency": currency,
        "offer_count": len(eligible_offers),
        "lowest_price": str(min(prices)),
        "highest_price": str(max(prices)),
        "average_price": str(mean(prices)),
        "median_price": str(median(prices)),
        "potential_savings": str(max(prices) - min(prices)),
        "best_offer": {
            **best_offer,
            "price": str(best_offer["price"]),
        },
        "offers": [
            {
                **offer,
                "price": str(offer["price"]),
            }
            for offer in eligible_offers
        ],
        "excluded_offers": excluded_offers,
        "message": "Prices represent currently available sample offers.",
    }
