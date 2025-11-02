"""Polygon.io data provider (stub implementation)."""
from datetime import date
from typing import Callable, AsyncIterator
import pandas as pd
from .provider_base import ProviderBase


class PolygonProvider(ProviderBase):
    """
    Polygon.io data provider.
    
    This is a stub implementation. To use:
    1. Install: pip install polygon-api-client
    2. Set POLYGON_API_KEY in .env
    3. Implement the methods below
    """
    
    def __init__(self, api_key: str):
        """Initialize Polygon provider."""
        self.api_key = api_key
        # Uncomment when ready to implement:
        # from polygon import RESTClient
        # self.client = RESTClient(api_key)
    
    def get_ohlc(self, symbol: str, timeframe: str, lookback: int) -> pd.DataFrame:
        """
        Get historical OHLC data from Polygon.
        
        Implementation needed:
        - Parse timeframe to Polygon format
        - Call client.get_aggs()
        - Convert to DataFrame
        """
        raise NotImplementedError(
            "Polygon provider not implemented. "
            "Use PROVIDER=mock or implement this method."
        )
    
    async def subscribe(
        self, 
        symbol: str, 
        timeframe: str, 
        on_bar: Callable[[dict], None]
    ) -> AsyncIterator[dict]:
        """
        Subscribe to real-time data from Polygon WebSocket.
        
        Implementation needed:
        - Connect to Polygon WebSocket
        - Subscribe to aggregates
        - Yield bars
        """
        raise NotImplementedError(
            "Polygon WebSocket not implemented. "
            "Use PROVIDER=mock or implement this method."
        )
        yield {}
    
    def get_earnings(self, symbol: str, start: date, end: date) -> list[dict]:
        """
        Get earnings events from Polygon.
        
        Implementation needed:
        - Call Polygon earnings API
        - Format results
        """
        raise NotImplementedError(
            "Polygon earnings not implemented. "
            "Use PROVIDER=mock or implement this method."
        )
