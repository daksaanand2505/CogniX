
from decimal import Decimal, InvalidOperation
from typing import Any


def make_purchase_decision(
    price_intelligence: dict[str, Any],
    product_evaluation: dict[str, Any],
    max_budget: Decimal | float | int | None = None,
    historical_prices: list[Decimal | float | int] | None = None,
) -> dict[str, Any]:
    """
    Generate a purchase decision using verified evidence.

    BUY: A verified offer meets the user's budget or historical
         price evidence supports purchasing.
    WAIT: Historical evidence indicates the current price is high.
    AVOID: No current verified offer fits the user's stated budget.
    INSUFFICIENT_EVIDENCE: Reliable evidence is not sufficient.
    """

    def result(decision: str, reasons: list[str]) -> dict[str, Any]:
        return {
            "decision": decision,
            "product_id": price_intelligence.get("product_id"),
            "reasons": reasons,
        }

    # 1. Check pricing evidence
    if price_intelligence.get("status") != "success":
        return result(
            "INSUFFICIENT_EVIDENCE",
            ["Reliable price comparison data is unavailable."],
        )

    if price_intelligence.get("offer_count", 0) < 1:
        return result(
            "INSUFFICIENT_EVIDENCE",
            ["No verified offers are available."],
        )

    # 2. Check product evaluation evidence
    scores = product_evaluation.get("scores", {})
    evidence_score = scores.get("evidence_quality", 0)

    if (
        product_evaluation.get("status") != "evaluated"
        or evidence_score < 50
    ):
        return result(
            "INSUFFICIENT_EVIDENCE",
            ["Product evaluation does not provide sufficient evidence."],
        )

    try:
        current_price = Decimal(
            str(price_intelligence["lowest_price"])
        )

        if not current_price.is_finite() or current_price <= 0:
            raise ValueError("Invalid current price")

    except (KeyError, InvalidOperation, ValueError, TypeError):
        return result(
            "INSUFFICIENT_EVIDENCE",
            ["The current price is missing or invalid."],
        )

    reasons = [
        f"Lowest verified marketplace price: {current_price}.",
        f"Evidence quality score: {evidence_score}/100.",
    ]

    # 3. Check user's budget, if supplied
    if max_budget is not None:
        try:
            budget = Decimal(str(max_budget))

            if not budget.is_finite() or budget <= 0:
                raise ValueError("Invalid budget")

        except (InvalidOperation, ValueError, TypeError):
            return result(
                "INSUFFICIENT_EVIDENCE",
                ["The supplied budget is invalid."],
            )

        if current_price > budget:
            reasons.append(
                f"The lowest offer exceeds your budget of {budget}."
            )
            return result("AVOID", reasons)

        reasons.append(
            f"The lowest offer is within your budget of {budget}."
        )
        return result("BUY", reasons)

    # 4. Check historical prices, if available
    if historical_prices:
        try:
            history = [
                Decimal(str(price))
                for price in historical_prices
            ]

            if any(
                not price.is_finite() or price <= 0
                for price in history
            ):
                raise ValueError("Invalid historical price")

        except (InvalidOperation, ValueError, TypeError):
            return result(
                "INSUFFICIENT_EVIDENCE",
                ["Historical price records contain invalid values."],
            )

        if len(history) < 3:
            return result(
                "INSUFFICIENT_EVIDENCE",
                ["At least three historical observations are required."],
            )

        historical_average = sum(history) / len(history)
        historical_lowest = min(history)

        reasons.append(
            f"Historical average price: {historical_average}."
        )

        if current_price <= historical_lowest:
            reasons.append(
                "Current price matches or beats the recorded historical low."
            )
            return result("BUY", reasons)

        if current_price > historical_average:
            reasons.append(
                "Current price is above its historical average."
            )
            return result("WAIT", reasons)

        reasons.append(
            "Current price is below the historical average "
            "but above the historical low."
        )

    # 5. No budget or sufficient historical evidence
    return result(
        "INSUFFICIENT_EVIDENCE",
        reasons + [
            "Current marketplace comparisons alone cannot predict "
            "whether this is the right time to purchase."
        ],
    )
