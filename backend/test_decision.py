
from app.data.sample_loader import load_sample_data
from app.services.pricing import calculate_price_intelligence
from app.services.evaluation import evaluate_product
from app.services.decision import make_purchase_decision


def get_samsung_evidence():
    products, listings = load_sample_data()

    product = next(
        p for p in products
        if p.product_id == "prod_001"
    )

    pricing = calculate_price_intelligence(product, listings)
    evaluation = evaluate_product(product, listings)

    return pricing, evaluation


def test_buy_when_price_is_within_budget():
    pricing, evaluation = get_samsung_evidence()

    result = make_purchase_decision(
        pricing,
        evaluation,
        max_budget=55000,
    )

    assert result["decision"] == "BUY"


def test_avoid_when_price_exceeds_budget():
    pricing, evaluation = get_samsung_evidence()

    result = make_purchase_decision(
        pricing,
        evaluation,
        max_budget=50000,
    )

    assert result["decision"] == "AVOID"


def test_insufficient_evidence_without_budget_or_history():
    pricing, evaluation = get_samsung_evidence()

    result = make_purchase_decision(
        pricing,
        evaluation,
    )

    assert result["decision"] == "INSUFFICIENT_EVIDENCE"


def test_wait_when_price_is_above_historical_average():
    pricing, evaluation = get_samsung_evidence()

    result = make_purchase_decision(
        pricing,
        evaluation,
        historical_prices=[50000, 51000, 52000],
    )

    assert result["decision"] == "WAIT"


def test_buy_when_price_matches_historical_low():
    pricing, evaluation = get_samsung_evidence()

    result = make_purchase_decision(
        pricing,
        evaluation,
        historical_prices=[52999, 55000, 56000],
    )

    assert result["decision"] == "BUY"
