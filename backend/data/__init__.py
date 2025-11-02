"""Data provider factory."""
from utils.config import config
from .provider_base import ProviderBase
from .provider_mock import MockProvider
from .provider_polygon import PolygonProvider
from .provider_historical import HistoricalProvider


def get_provider() -> ProviderBase:
    """Get the configured data provider."""
    provider_type = config.PROVIDER.lower()
    
    if provider_type == "mock":
        return MockProvider()
    
    elif provider_type == "historical":
        return HistoricalProvider()
    
    elif provider_type == "polygon":
        if not config.POLYGON_API_KEY:
            raise ValueError("POLYGON_API_KEY not set in environment")
        return PolygonProvider(config.POLYGON_API_KEY)
    
    elif provider_type in ["iex", "alpaca"]:
        raise NotImplementedError(
            f"{provider_type} provider not implemented yet. Use PROVIDER=mock or PROVIDER=historical"
        )
    
    else:
        raise ValueError(
            f"Unknown provider: {provider_type}. "
            f"Valid options: mock, historical, polygon, iex, alpaca"
        )


# Global provider instance
provider = get_provider()
