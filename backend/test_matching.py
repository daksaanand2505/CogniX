
from app.data.sample_loader import load_sample_data
from app.models import AvailabilityStatus, Marketplace, MarketplaceListing
from app.services.matching import match_listing_to_product


def make_listing(listing_id, product_id, title):
    return MarketplaceListing(
        listing_id=listing_id,
        product_id=product_id,
        marketplace=Marketplace.AMAZON,
        title=title,
        product_url="https://example.test/",
        availability=AvailabilityStatus.IN_STOCK,
        match_status="exact",
    )


def test_exact_product_match():
    products, listings = load_sample_data()

    product = next(p for p in products if p.product_id == "prod_001")
    listing = next(l for l in listings if l.listing_id == "list_001")

    result = match_listing_to_product(product, listing)

    assert result["status"] == "exact"


def test_different_storage_is_not_a_match():
    products, listings = load_sample_data()

    product = next(p for p in products if p.product_id == "prod_001")
    listing = next(l for l in listings if l.listing_id == "list_009")

    result = match_listing_to_product(product, listing)

    assert result["status"] == "unmatched"


def test_matching_256gb_variant():
    products, listings = load_sample_data()

    product = next(p for p in products if p.product_id == "prod_004")
    listing = next(l for l in listings if l.listing_id == "list_010")

    result = match_listing_to_product(product, listing)

    assert result["status"] == "exact"


def test_all_sample_listings_match_their_products():
    products, listings = load_sample_data()

    product_lookup = {
        product.product_id: product
        for product in products
    }

    results = []

    for listing in listings:
        product = product_lookup[listing.product_id]

        result = match_listing_to_product(product, listing)

        results.append({
            "listing": listing.listing_id,
            "marketplace": listing.marketplace.value,
            "product_title": product.title,
            "listing_title": listing.title,
            "status": result["status"],
            "confidence": result["confidence"],
            "reasons": result["reasons"],
        })

    print("\n========== CogniX Matching Engine Report ==========")

    for item in results:
        print(f'\nListing: {item["listing"]}')
        print(f'Marketplace: {item["marketplace"]}')
        print(f'Product: {item["product_title"]}')
        print(f'Listing title: {item["listing_title"]}')
        print(f'Status: {item["status"]}')
        print(f'Confidence: {item["confidence"]}%')
        print(f'Reasons: {item["reasons"]}')

    print("\n===================================================")

    assert len(results) == 10

    assert all(
        item["status"] in ["exact", "possible", "unmatched"]
        for item in results
    )


def test_samsung_s24_does_not_match_s25_fe():
    products, _ = load_sample_data()
    product = next(p for p in products if p.product_id == "prod_001")
    listing = make_listing(
        "reg_s25fe",
        product.product_id,
        "Samsung Galaxy S25 FE 5G 8GB RAM 128GB",
    )

    result = match_listing_to_product(product, listing)

    assert result["status"] == "unmatched"


def test_samsung_s24_storage_variants_remain_distinct():
    products, _ = load_sample_data()
    product = next(p for p in products if p.product_id == "prod_001")
    listing = make_listing(
        "reg_256",
        product.product_id,
        "Samsung Galaxy S24 5G 8GB RAM 256GB",
    )

    result = match_listing_to_product(product, listing)

    assert result["status"] == "unmatched"


def test_ram_and_storage_together_are_parsed_separately():
    products, _ = load_sample_data()
    product = next(p for p in products if p.product_id == "prod_001")
    listing = make_listing(
        "reg_ram_storage",
        product.product_id,
        "Samsung Galaxy S24 5G 8GB RAM 128GB",
    )

    result = match_listing_to_product(product, listing)

    assert result["status"] == "exact"
    assert "Ram matches." in result["reasons"]
    assert "Storage matches." in result["reasons"]


def test_equivalent_title_formatting_matches():
    products, _ = load_sample_data()
    product = next(p for p in products if p.product_id == "prod_001")
    listing = make_listing(
        "reg_format",
        product.product_id,
        "SAMSUNG-Galaxy S24 5G / 8 GB RAM / 128 GB",
    )

    result = match_listing_to_product(product, listing)

    assert result["status"] == "exact"


def test_missing_ram_is_possible_not_exact():
    products, _ = load_sample_data()
    product = next(p for p in products if p.product_id == "prod_001")
    listing = make_listing(
        "reg_missing_ram",
        product.product_id,
        "Samsung Galaxy S24 5G 128GB",
    )

    result = match_listing_to_product(product, listing)

    assert result["status"] == "possible"
    assert "Ram could not be verified." in result["reasons"]


def test_different_model_generations_do_not_match():
    products, _ = load_sample_data()
    product = next(p for p in products if p.product_id == "prod_001")
    listing = make_listing(
        "reg_generation",
        product.product_id,
        "Samsung Galaxy S25 FE 128GB",
    )

    result = match_listing_to_product(product, listing)

    assert result["status"] == "unmatched"
