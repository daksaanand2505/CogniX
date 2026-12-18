
from app.data.sample_loader import load_sample_data
from app.services.pricing import calculate_price_intelligence


def test_samsung_128gb_price_intelligence():
    products, listings = load_sample_data()

    product = next(
        p for p in products
        if p.product_id == "prod_001"
    )

    result = calculate_price_intelligence(product, listings)

    assert result["status"] == "success"
    assert result["offer_count"] == 2
    assert result["lowest_price"] == "52999"
    assert result["highest_price"] == "54999"
    assert result["potential_savings"] == "2000"


def test_samsung_256gb_price_intelligence():
    products, listings = load_sample_data()

    product = next(
        p for p in products
        if p.product_id == "prod_004"
    )

    result = calculate_price_intelligence(product, listings)

    assert result["status"] == "success"
    assert result["offer_count"] == 2
    assert result["lowest_price"] == "58999"
    assert result["highest_price"] == "59999"
    assert result["potential_savings"] == "1000"

from copy import deepcopy


def test_out_of_stock_listing_is_excluded():
    products, listings = load_sample_data()
    product = next(p for p in products if p.product_id == "prod_001")

    test_listings = deepcopy(listings)

    for listing in test_listings:
        if listing.listing_id == "list_001":
            listing.availability = "out_of_stock"

    result = calculate_price_intelligence(product, test_listings)

    assert result["offer_count"] == 1
    assert all(
        offer["listing_id"] != "list_001"
        for offer in result["offers"]
    )


def test_invalid_price_is_excluded():
    products, listings = load_sample_data()
    product = next(p for p in products if p.product_id == "prod_001")

    test_listings = deepcopy(listings)

    for listing in test_listings:
        if listing.listing_id == "list_001":
            listing.price = 0

    result = calculate_price_intelligence(product, test_listings)

    assert result["offer_count"] == 1
    assert any(
        item["listing_id"] == "list_001"
        and item["reason"] == "Price is missing or invalid."
        for item in result["excluded_offers"]
    )


def test_no_verified_offers_returns_insufficient_data():
    products, listings = load_sample_data()
    product = next(p for p in products if p.product_id == "prod_001")

    test_listings = deepcopy(listings)

    for listing in test_listings:
        if listing.product_id == product.product_id:
            listing.availability = "out_of_stock"

    result = calculate_price_intelligence(product, test_listings)

    assert result["status"] == "insufficient_data"
    assert result["offer_count"] == 0
    assert result["offers"] == []


def test_mixed_currencies_are_not_compared():
    products, listings = load_sample_data()
    product = next(p for p in products if p.product_id == "prod_001")

    test_listings = deepcopy(listings)

    for listing in test_listings:
        if listing.listing_id == "list_002":
            listing.currency = "USD"

    result = calculate_price_intelligence(product, test_listings)

    assert result["status"] == "mixed_currencies"
    assert result["offer_count"] == 2
    assert "Currency conversion" in result["message"]
