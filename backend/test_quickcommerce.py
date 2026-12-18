
import pytest

from app.providers.quickcommerce_provider import (
    QuickCommerceProductProvider,
)


@pytest.fixture
def provider():
    instance = QuickCommerceProductProvider()
    instance.api_key = "test-key"
    return instance


def test_extracts_results_from_marketplace_response(provider):
    payload = {
        "data": {
            "results": {
                "Amazon": [
                    {
                        "id": "amazon-1",
                        "name": "Samsung Galaxy S24 8GB RAM 128GB",
                        "brand": "Samsung",
                        "offer_price": 54999,
                        "available": True,
                        "inventory": 5,
                        "deeplink": "https://example.com/product",
                    }
                ],
                "Flipkart": [
                    {
                        "id": "flipkart-1",
                        "name": "Samsung Galaxy S24 8GB RAM 128GB",
                        "brand": "Samsung",
                        "offer_price": 52999,
                        "available": True,
                        "inventory": 3,
                        "deeplink": "https://example.com/product2",
                    }
                ],
            }
        }
    }

    raw = provider._extract_platform_results(payload)
    products, listings = provider._normalize_results(raw)

    assert len(products) == 1
    assert len(listings) == 2

    assert products[0].brand == "Samsung"
    assert products[0].attributes["storage"] == "128GB"
    assert products[0].attributes["ram"] == "8GB"

    assert {listing.marketplace.value for listing in listings} == {
        "amazon",
        "flipkart",
    }


def test_different_storage_variants_remain_separate(provider):
    raw = [
        (
            "Amazon",
            {
                "id": "s24-128",
                "name": "Samsung Galaxy S24 8GB RAM 128GB",
                "brand": "Samsung",
                "offer_price": 54999,
                "available": True,
            },
        ),
        (
            "Flipkart",
            {
                "id": "s24-256",
                "name": "Samsung Galaxy S24 8GB RAM 256GB",
                "brand": "Samsung",
                "offer_price": 59999,
                "available": True,
            },
        ),
    ]

    products, listings = provider._normalize_results(raw)

    assert len(products) == 2
    assert len(listings) == 2

    storage_values = {
        product.attributes["storage"]
        for product in products
    }

    assert storage_values == {"128GB", "256GB"}


def test_zero_price_is_not_used(provider):
    raw = [
        (
            "Amazon",
            {
                "id": "zero-price",
                "name": "Samsung Galaxy S24 8GB RAM 128GB",
                "brand": "Samsung",
                "offer_price": 0,
                "available": True,
            },
        )
    ]

    products, listings = provider._normalize_results(raw)

    assert len(products) == 1
    assert listings[0].price is None


def test_out_of_stock_listing_is_preserved(provider):
    raw = [
        (
            "Amazon",
            {
                "id": "out-of-stock",
                "name": "Samsung Galaxy S24 8GB RAM 128GB",
                "brand": "Samsung",
                "offer_price": 54999,
                "available": False,
                "inventory": 0,
            },
        )
    ]

    products, listings = provider._normalize_results(raw)

    assert len(listings) == 1
    assert listings[0].availability.value == "out_of_stock"


def test_tata_cliq_platform_mapping(provider):
    raw = [
        (
            "TataCliq",
            {
                "id": "tata-1",
                "name": "Apple iPhone 15 128GB",
                "brand": "Apple",
                "offer_price": 59900,
                "available": True,
            },
        )
    ]

    products, listings = provider._normalize_results(raw)

    assert len(products) == 1
    assert listings[0].marketplace.value == "tata_cliq"


def test_missing_results_returns_empty_lists(provider):
    payload = {"data": {"results": {}}}

    raw = provider._extract_platform_results(payload)
    products, listings = provider._normalize_results(raw)

    assert products == []
    assert listings == []

def test_quantity_ram_is_not_mistaken_for_storage(provider):
    raw = [
        (
            "Flipkart",
            {
                "id": "s24-quantity",
                "name": (
                    "Samsung Galaxy S24 Snapdragon 8 Gen 3 "
                    "5G (Onyx Black, 128 GB)"
                ),
                "brand": "Samsung",
                "quantity": "8 GB RAM",
                "offer_price": 54999,
                "available": True,
            },
        )
    ]

    products, _ = provider._normalize_results(raw)

    assert products[0].attributes["ram"] == "8GB"
    assert products[0].attributes["storage"] == "128GB"


def test_quantity_5g_is_not_mistaken_for_storage(provider):
    raw = [
        (
            "Amazon",
            {
                "id": "s24-5g",
                "name": "Samsung Galaxy S24 5G",
                "brand": "Samsung",
                "quantity": "5G",
                "offer_price": 54999,
                "available": True,
            },
        )
    ]

    products, _ = provider._normalize_results(raw)

    assert "storage" not in products[0].attributes


def test_equivalent_marketplace_titles_are_grouped(provider):
    raw = [
        (
            "Amazon",
            {
                "id": "amazon-s24",
                "name": (
                    "Galaxy S24 5G "
                    "(Amber Yellow, 8GB RAM 128GB Storage)"
                ),
                "brand": "Samsung",
                "quantity": "5G",
                "offer_price": 59990,
                "available": True,
            },
        ),
        (
            "Flipkart",
            {
                "id": "flipkart-s24",
                "name": (
                    "Samsung Galaxy S24 5G Snapdragon "
                    "(Onyx Black, 128 GB) (8 GB RAM)"
                ),
                "brand": "Samsung",
                "quantity": "8 GB RAM",
                "offer_price": 54999,
                "available": True,
            },
        ),
    ]

    products, listings = provider._normalize_results(raw)

    assert len(products) == 1
    assert len(listings) == 2
    assert listings[0].product_id == listings[1].product_id
    assert products[0].attributes["ram"] == "8GB"
    assert products[0].attributes["storage"] == "128GB"


def test_different_samsung_models_are_not_grouped(provider):
    raw = [
        (
            "Amazon",
            {
                "id": "s24",
                "name": "Samsung Galaxy S24 128GB",
                "brand": "Samsung",
                "offer_price": 54999,
                "available": True,
            },
        ),
        (
            "Flipkart",
            {
                "id": "s24fe",
                "name": "Samsung Galaxy S24 FE 128GB",
                "brand": "Samsung",
                "offer_price": 39999,
                "available": True,
            },
        ),
    ]

    products, _ = provider._normalize_results(raw)

    assert len(products) == 2
