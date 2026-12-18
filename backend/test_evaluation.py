
from app.data.sample_loader import load_sample_data
from app.services.evaluation import evaluate_product


def test_samsung_product_evaluation():
    products, listings = load_sample_data()

    product = next(
        p for p in products
        if p.product_id == "prod_001"
    )

    result = evaluate_product(product, listings)

    assert result["status"] == "evaluated"
    assert result["scores"]["specification_completeness"] == 100
    assert result["scores"]["evidence_quality"] == 100
    assert result["listing_summary"]["total"] == 3
    assert result["listing_summary"]["exact_matches"] == 2
    assert result["listing_summary"]["possible_matches"] == 1
    assert result["listing_summary"]["verified_in_stock_offers"] == 2


def test_product_without_listings():
    products, _ = load_sample_data()

    product = products[0]

    result = evaluate_product(product, [])

    assert result["status"] == "insufficient_data"
    assert result["listing_summary"]["total"] == 0


def test_product_without_specifications():
    products, listings = load_sample_data()

    product = products[0].model_copy(
        update={"attributes": {}}
    )

    result = evaluate_product(product, listings)

    assert result["scores"]["specification_completeness"] == 0


def test_evaluation_contains_limitations():
    products, listings = load_sample_data()

    result = evaluate_product(products[0], listings)

    assert len(result["limitations"]) == 3
    assert any(
        "Historical price trends" in item
        for item in result["limitations"]
    )
