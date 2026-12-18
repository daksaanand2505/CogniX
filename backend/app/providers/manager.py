
from app.config import COGNIX_DATA_PROVIDER
from app.providers.base import BaseProductProvider
from app.providers.sample_provider import SampleProductProvider
from app.providers.quickcommerce_provider import (
    QuickCommerceProductProvider,
)


class ProviderManager:
    """Central manager for CogniX product data providers."""

    def __init__(self, provider: BaseProductProvider | None = None):
        if provider is not None:
            self.provider = provider

        elif COGNIX_DATA_PROVIDER == "quickcommerce":
            self.provider = QuickCommerceProductProvider()

        else:
            self.provider = SampleProductProvider()

    async def search_products(self, query: str):
        return await self.provider.search_products(query)

    async def get_status(self):
        return await self.provider.get_status()


provider_manager = ProviderManager()
