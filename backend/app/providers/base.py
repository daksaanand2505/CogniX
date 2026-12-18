
from abc import ABC, abstractmethod
from typing import Any

from app.models import Product, MarketplaceListing


class BaseProductProvider(ABC):
    """
    Common interface for all CogniX product data providers.

    Every provider, whether live or local, must implement
    product search and provider status reporting.
    """

    name: str = "base"
    is_live: bool = False

    @abstractmethod
    async def search_products(
        self,
        query: str,
    ) -> tuple[list[Product], list[MarketplaceListing]]:
        """Search for products and their marketplace listings."""
        pass

    @abstractmethod
    async def get_status(self) -> dict[str, Any]:
        """Return the provider's current availability and mode."""
        pass
