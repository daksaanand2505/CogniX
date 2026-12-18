
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.providers.manager import provider_manager
from app.providers.quickcommerce_provider import (
    QuickCommerceProviderError,
)
from app.services.matching import match_listing_to_product


router = APIRouter(
    prefix="/api/products",
    tags=["Products"],
)


class ProductSearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=200)


@router.post("/search")
async def search_products(request: ProductSearchRequest):

    query = request.query.strip()

    if not query:
        raise HTTPException(
            status_code=400,
            detail="Search query cannot be empty.",
        )

    try:
        products, listings = await provider_manager.search_products(
            query
        )

        product_lookup = {
            product.product_id: product
            for product in products
        }

        enriched_listings = []

        for listing in listings:
            product = product_lookup.get(listing.product_id)

            if product is None:
                continue

            match_result = match_listing_to_product(
                product,
                listing,
            )

            listing_data = listing.model_dump(mode="json")

            listing_data["match_status"] = match_result["status"]
            listing_data["match_confidence"] = match_result["confidence"]
            listing_data["match_reasons"] = match_result["reasons"]

            enriched_listings.append(listing_data)

        match_summary = {
            "exact": 0,
            "possible": 0,
            "unmatched": 0,
        }

        for listing in enriched_listings:
            status = listing["match_status"]

            if status in match_summary:
                match_summary[status] += 1

        provider_status = await provider_manager.get_status()
        is_live = provider_status.get("is_live", False)

        return {
            "success": True,
            "query": query,
            "data_mode": (
                "live" if is_live else "sample"
            ),
            "notice": (
                "Live marketplace search results. "
                "Prices and availability may change."
                if is_live
                else
                "Demonstration data only. "
                "Prices are not live marketplace prices."
            ),
            "provider": provider_status.get("provider"),
            "product_count": len(products),
            "listing_count": len(enriched_listings),
            "match_summary": match_summary,
            "products": [
                product.model_dump(mode="json")
                for product in products
            ],
            "listings": enriched_listings,
        }

    except QuickCommerceProviderError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error),
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Product search failed: {str(error)}",
        )
