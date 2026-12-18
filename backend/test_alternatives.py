
from app.data.sample_loader import load_sample_data
from app.services.alternatives import find_alternatives


def get_sample_products():
    return load_sample_data()


def test_finds_alternatives_in_same_category():
    products, listings = get_sample_products()

    product = next(
        p for p in products
        if p.product_id == "prod_001"
    )

    result = find_alternatives(product, products, listings)

    assert result["product_id"] == product.product_id

    for alternative in result["alternatives"]:
        assert alternative["category"] == product.category
        assert alternative["product_id"] != product.product_id


def test_does_not_recommend_same_product_variant():
    products, listings = get_sample_products()

    product = next(
        p for p in products
        if p.product_id == "prod_001"
    )

    result = find_alternatives(product, products, listings)

    alternative_ids = [
        item["product_id"]
        for item in result["alternatives"]
    ]

    # prod_004 is the 256GB variant of the same Samsung model.
    assert "prod_004" not in alternative_ids


def test_alternatives_include_explainable_comparisons():
    products, listings = get_sample_products()

    product = next(
        p for p in products
        if p.product_id == "prod_001"
    )

    result = find_alternatives(product, products, listings)

    for alternative in result["alternatives"]:
        assert "shared_specifications" in alternative
        assert "differing_specifications" in alternative
        assert "reasons" in alternative
        assert len(alternative["reasons"]) > 0


def test_respects_alternative_limit():
    products, listings = get_sample_products()

    product = next(
        p for p in products
        if p.product_id == "prod_001"
    )

    result = find_alternatives(
        product,
        products,
        listings,
        limit=1,
    )

    assert len(result["alternatives"]) <= 1


def test_handles_missing_category():
    products, listings = get_sample_products()

    product = products[0].model_copy(
        update={"category": ""}
    )

    result = find_alternatives(product, products, listings)

    assert result["alternatives"] == []
    assert "category" in result["message"].lower()


def test_handles_no_matching_alternatives():
    products, listings = get_sample_products()

    product = products[0]

    isolated_product = product.model_copy(
        update={"category": "unique_test_category"}
    )

    result = find_alternatives(
        isolated_product,
        products,
        listings,
    )

    assert result["alternative_count"] == 0
    assert result["alternatives"] == []
