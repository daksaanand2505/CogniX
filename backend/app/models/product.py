from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, ConfigDict


class Marketplace(str, Enum):
    AMAZON = "amazon"
    FLIPKART = "flipkart"
    TATA_CLIQ = "tata_cliq"


class AvailabilityStatus(str, Enum):
    IN_STOCK = "in_stock"
    OUT_OF_STOCK = "out_of_stock"
    UNKNOWN = "unknown"


class MatchStatus(str, Enum):
    EXACT = "exact"
    POSSIBLE = "possible"
    UNMATCHED = "unmatched"


class Product(BaseModel):
    """Canonical product independent of its marketplace."""

    model_config = ConfigDict(str_strip_whitespace=True)

    product_id: str
    title: str
    brand: str | None = None
    model_number: str | None = None
    category: str
    description: str | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)
    variant: str | None = None


class MarketplaceListing(BaseModel):
    """A marketplace-specific listing for a canonical product."""

    model_config = ConfigDict(str_strip_whitespace=True)

    listing_id: str
    product_id: str
    marketplace: Marketplace
    title: str
    product_url: str
    seller: str | None = None
    price: Decimal | None = Field(default=None, ge=0)
    currency: str = "INR"
    availability: AvailabilityStatus = AvailabilityStatus.UNKNOWN
    match_status: MatchStatus = MatchStatus.UNMATCHED
    last_updated: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class PriceObservation(BaseModel):
    """A historical record of a listing's observed price."""

    observation_id: str
    listing_id: str
    price: Decimal = Field(ge=0)
    currency: str = "INR"
    observed_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    source: str = "sample"
