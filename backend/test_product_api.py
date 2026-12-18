
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_samsung_search_returns_matching_results():
    response = client.post(
        "/api/products/search",
        json={"query": "Samsung"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["data_mode"] == "sample"
    assert data["product_count"] == 2
    assert data["listing_count"] == 5

    assert data["match_summary"] == {
        "exact": 4,
        "possible": 1,
        "unmatched": 0,
    }


def test_listings_include_matching_explanations():
    response = client.post(
        "/api/products/search",
        json={"query": "Samsung"},
    )

    listings = response.json()["listings"]

    for listing in listings:
        assert "match_status" in listing
        assert "match_confidence" in listing
        assert "match_reasons" in listing

        assert listing["match_status"] in [
            "exact",
            "possible",
            "unmatched",
        ]


def test_samsung_variants_remain_separate():
    response = client.post(
        "/api/products/search",
        json={"query": "Samsung"},
    )

    products = response.json()["products"]

    storage_values = {
        product["attributes"]["storage"]
        for product in products
    }

    assert storage_values == {"128GB", "256GB"}


def test_unknown_product_returns_empty_results():
    response = client.post(
        "/api/products/search",
        json={"query": "UnknownProduct123"},
    )

    data = response.json()

    assert response.status_code == 200
    assert data["product_count"] == 0
    assert data["listing_count"] == 0
