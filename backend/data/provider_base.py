"""Base class for market data providers."""
from abc import ABC, abstractmethod
from datetime import date
from typing import Callable, AsyncIterator
import pandas as pd


class ProviderBase(ABC):
    """Abstract base class for market data providers."""
    
    @abstractmethod
    def get_ohlc(self, symbol: str, timeframe: str, lookback: int) -> pd.DataFrame:
        """
        Get historical OHLC data.
        
        Args:
            symbol: Stock symbol
            timeframe: Timeframe (1m, 5m, 1h, 1d, etc.)
            lookback: Number of bars to retrieve
            
        Returns:
            DataFrame with columns: timestamp, open, high, low, close, volume
        """
        pass
    
    @abstractmethod
    async def subscribe(
        self, 
        symbol: str, 
        timeframe: str, 
        on_bar: Callable[[dict], None]
    ) -> AsyncIterator[dict]:
        """
        Subscribe to real-time bar updates.
        
        Args:
            symbol: Stock symbol
            timeframe: Timeframe
            on_bar: Callback function for new bars
            
        Yields:
            Bar data as dict
        """
        pass
    
    @abstractmethod
    def get_earnings(self, symbol: str, start: date, end: date) -> list[dict]:
        """
        Get earnings events for a symbol.
        
        Args:
            symbol: Stock symbol
            start: Start date
            end: End date
            
        Returns:
            List of earnings events
        """
        pass
    
    def validate_timeframe(self, timeframe: str) -> bool:
        """Validate timeframe format."""
        valid_units = ['s', 'm', 'h', 'd', 'w', 'M']
        if not timeframe or len(timeframe) < 2:
            return False
        return timeframe[-1] in valid_units and timeframe[:-1].isdigit()
