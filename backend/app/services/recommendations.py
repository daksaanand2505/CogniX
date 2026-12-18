
from typing import Any

from app.models import Product


def generate_recommendation(
    product: Product,
    price_intelligence: dict[str, Any],
    product_evaluation: dict[str, Any],
    purchase_decision: dict[str, Any],
) -> dict[str, Any]:
    """
    Generate an explainable purchase recommendation using
    verified pricing, product evidence, and purchase decision data.
    """

    reasons: list[str] = []
    limitations: list[str] = []

    product_id = product.product_id

    price_status = price_intelligence.get("status")
    evaluation_status = product_evaluation.get("status")
    decision = purchase_decision.get("decision", "INSUFFICIENT_EVIDENCE")

    if price_status != "success":
        return {
            "product_id": product_id,
            "recommendation": "INSUFFICIENT_EVIDENCE",
            "recommended_offer": None,
            "reasons": [
                "Reliable price comparison data is not available."
            ],
            "limitations": [
                "A verified in-stock marketplace offer could not be established."
            ],
        }

    if evaluation_status != "evaluated":
        return {
            "product_id": product_id,
            "recommendation": "INSUFFICIENT_EVIDENCE",
            "recommended_offer": None,
            "reasons": [
                "There is not enough product evidence to make a reliable recommendation."
            ],
            "limitations": product_evaluation.get("limitations", []),
        }

    best_offer = price_intelligence.get("best_offer")

    if not best_offer:
        return {
            "product_id": product_id,
            "recommendation": "INSUFFICIENT_EVIDENCE",
            "recommended_offer": None,
            "reasons": [
                "No verified best offer is available."
            ],
            "limitations": [
                "The system could not identify a reliable marketplace offer."
            ],
        }

    reasons.append(
        "The recommended offer has the lowest verified price among eligible exact-match listings."
    )

    lowest_price = price_intelligence.get("lowest_price")
    highest_price = price_intelligence.get("highest_price")
    potential_savings = price_intelligence.get("potential_savings")

    if potential_savings is not None:
        reasons.append(
            f"Comparing verified offers shows a potential saving of {potential_savings}."
        )

    if lowest_price is not None and highest_price is not None:
        reasons.append(
            f"Verified marketplace prices range from {lowest_price} to {highest_price}."
        )

    evidence_quality = product_evaluation.get(
        "scores", {}
    ).get("evidence_quality")

    if evidence_quality is not None:
        reasons.append(
            f"Product evidence quality score: {evidence_quality}/100."
        )

    if decision == "BUY":
        recommendation = "BUY"
        reasons.append(
            "The purchase decision engine considers this offer suitable under the supplied conditions."
        )
    elif decision == "WAIT":
        recommendation = "WAIT"
        reasons.append(
            "Historical price evidence suggests waiting may be worthwhile."
        )
    elif decision == "AVOID":
        recommendation = "AVOID"
        reasons.append(
            "The current offer does not satisfy the supplied purchase conditions."
        )
    else:
        recommendation = "INSUFFICIENT_EVIDENCE"
        reasons.append(
            "There is not enough information to confidently recommend buying or waiting."
        )

    limitations.extend(product_evaluation.get("limitations", []))

    if price_intelligence.get("historical_data_available") is not True:
        limitations.append(
            "Reliable historical price data is unavailable; price trends cannot be established."
        )

    return {
        "product_id": product_id,
        "recommendation": recommendation,
        "recommended_offer": best_offer,
        "reasons": reasons,
        "limitations": limitations,
    }
