
from app.data.sample_loader import load_sample_data
from app.services.pricing import calculate_price_intelligence
from app.services.evaluation import evaluate_product
from app.services.decision import make_purchase_decision
from app.services.recommendations import generate_recommendation


def get_samsung_recommendation():
    products, listings = load_sample_data()

    product = next(
        p for p in products
        if p.product_id == "prod_001"
    )

    product_listings = [
        listing for listing in listings
        if listing.product_id == product.product_id
    ]

    pricing = calculate_price_intelligence(
        product, product_listings
    )

    evaluation = evaluate_product(
        product, product_listings
    )

    decision = make_purchase_decision(
        pricing,
        evaluation,
        max_budget=55000,
    )

    return generate_recommendation(
        product,
        pricing,
        evaluation,
        decision,
    )


def test_recommendation_selects_verified_best_offer():
    result = get_samsung_recommendation()

    assert result["recommended_offer"] is not None
    assert result["recommended_offer"]["price"] == "52999"
    assert result["recommendation"] == "BUY"


def test_recommendation_contains_explanations():
    result = get_samsung_recommendation()

    assert len(result["reasons"]) > 0
    assert any(
        "lowest verified price" in reason
        for reason in result["reasons"]
    )


def test_recommendation_contains_limitations():
    result = get_samsung_recommendation()

    assert len(result["limitations"]) > 0
    assert any(
        "historical price" in limitation.lower()
        for limitation in result["limitations"]
    )


def test_recommendation_rejects_insufficient_pricing():
    products, _ = load_sample_data()
    product = products[0]

    result = generate_recommendation(
        product,
        {"status": "insufficient_data"},
        {"status": "evaluated"},
        {"decision": "BUY"},
    )

    assert result["recommendation"] == "INSUFFICIENT_EVIDENCE"
    assert result["recommended_offer"] is None


def test_recommendation_rejects_insufficient_evaluation():
    products, _ = load_sample_data()
    product = products[0]

    result = generate_recommendation(
        product,
        {
            "status": "success",
            "best_offer": {"price": "52999"},
            "lowest_price": "52999",
            "highest_price": "54999",
            "potential_savings": "2000",
        },
        {"status": "low_evidence"},
        {"decision": "BUY"},
    )

    assert result["recommendation"] == "INSUFFICIENT_EVIDENCE"
    assert result["recommended_offer"] is None
