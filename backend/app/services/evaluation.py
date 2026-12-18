
from typing import Any

from app.models import Product, MarketplaceListing, AvailabilityStatus
from app.services.matching import match_listing_to_product


def evaluate_product(
    product: Product,
    listings: list[MarketplaceListing],
) -> dict[str, Any]:
    """
    Evaluate product information quality and marketplace availability.

    This engine does not invent review scores or product quality ratings.
    It evaluates only the evidence currently available.
    """

    # 1. Evaluate specification completeness
    attributes = product.attributes or {}

    specification_count = len(attributes)
    populated_specs = sum(
        1 for value in attributes.values()
        if value is not None and str(value).strip()
    )

    specification_score = (
        round(populated_specs / specification_count * 100)
        if specification_count > 0
        else 0
    )

    # 2. Evaluate marketplace listings
    relevant_listings = [
        listing for listing in listings
        if listing.product_id == product.product_id
    ]

    exact_matches = []
    possible_matches = []
    unmatched_listings = []
    in_stock_offers = []

    for listing in relevant_listings:
        match = match_listing_to_product(product, listing)

        if match["status"] == "exact":
            exact_matches.append(listing)
        elif match["status"] == "possible":
            possible_matches.append(listing)
        else:
            unmatched_listings.append(listing)

        availability = getattr(
            listing.availability,
            "value",
            listing.availability,
        )

        if (
            match["status"] == "exact"
            and availability == AvailabilityStatus.IN_STOCK.value
            and listing.price is not None
            and listing.price > 0
        ):
            in_stock_offers.append(listing)

    # 3. Calculate evidence score
    evidence_score = 0
    evidence_reasons = []

    if specification_count > 0:
        evidence_score += 30
        evidence_reasons.append(
            "Product specifications are available."
        )

    if exact_matches:
        evidence_score += 30
        evidence_reasons.append(
            "At least one exact marketplace match was verified."
        )

    if in_stock_offers:
        evidence_score += 20
        evidence_reasons.append(
            "Verified in-stock offers with valid prices are available."
        )

    if len({
        listing.marketplace.value
        for listing in in_stock_offers
    }) >= 2:
        evidence_score += 20
        evidence_reasons.append(
            "Offers are available across multiple marketplaces."
        )

    # 4. Build evaluation status
    if not relevant_listings:
        status = "insufficient_data"
    elif not exact_matches:
        status = "low_evidence"
    elif not in_stock_offers:
        status = "limited_availability"
    else:
        status = "evaluated"

    # 5. Return explainable evaluation
    return {
        "product_id": product.product_id,
        "product_title": product.title,
        "status": status,
        "scores": {
            "specification_completeness": specification_score,
            "evidence_quality": evidence_score,
        },
        "listing_summary": {
            "total": len(relevant_listings),
            "exact_matches": len(exact_matches),
            "possible_matches": len(possible_matches),
            "unmatched": len(unmatched_listings),
            "verified_in_stock_offers": len(in_stock_offers),
        },
        "evidence_reasons": evidence_reasons,
        "limitations": [
            "Customer reviews and ratings are not evaluated.",
            "Historical price trends are not available yet.",
            "Product performance is not independently verified.",
        ],
    }
