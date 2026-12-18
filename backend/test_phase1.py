
from fastapi.testclient import TestClient

from app.main import app
from app.data.sample_loader import load_sample_data
from app.providers.sample_provider import SampleProductProvider

import asyncio


client = TestClient(app)


def test_sample_data_loads():
    products, listings = load_sample_data()

    assert len(products) == 4
    assert len(listings) == 10


def test_sample_provider_search():
    provider = SampleProductProvider()

    products, listings = asyncio.run(
        provider.search_products("Samsung")
    )

    assert len(products) == 2
    assert len(listings) == 5


def test_health_endpoint():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_provider_status_endpoint():
    response = client.get("/api/providers/status")

    assert response.status_code == 200
    assert response.json()["provider"] == "local_sample"
    assert response.json()["is_live"] is False


def test_product_search_endpoint():
    response = client.post(
        "/api/products/search",
        json={"query": "Samsung"},
    )

    data = response.json()

    assert response.status_code == 200
    assert data["success"] is True
    assert data["data_mode"] == "sample"
    assert data["product_count"] == 2
    assert data["listing_count"] == 5


def test_unknown_product_search():
    response = client.post(
        "/api/products/search",
        json={"query": "NonexistentProduct"},
    )

    assert response.status_code == 200
    assert response.json()["product_count"] == 0
    assert response.json()["listing_count"] == 0
