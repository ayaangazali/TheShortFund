"""Mock data provider with random-walk bars."""
import asyncio
from datetime import datetime, date, timedelta
from typing import Callable, AsyncIterator
import pandas as pd
import numpy as np
from .provider_base import ProviderBase


class MockProvider(ProviderBase):
    """Mock provider generating random-walk OHLC data."""
    
    def __init__(self, seed: int = 42):
        """Initialize mock provider."""
        self.seed = seed
        np.random.seed(seed)
        self.base_prices = {
            "AAPL": 187.50,
            "MSFT": 378.91,
            "GOOGL": 141.80,
            "TSLA": 242.84,
            "SPY": 450.12,
            "QQQ": 377.63,
            "NVDA": 495.22,
            "AMZN": 178.35,
            "META": 484.03,
        }
    
    def get_ohlc(self, symbol: str, timeframe: str, lookback: int) -> pd.DataFrame:
        """Generate mock historical OHLC data using random walk."""
        base_price = self.base_prices.get(symbol, 100.0)
        
        # Generate random walk
        returns = np.random.normal(0.0001, 0.015, lookback)
        prices = base_price * np.exp(np.cumsum(returns))
        
        # Generate OHLC bars
        data = []
        now = datetime.now()
        
        for i in range(lookback):
            close = prices[i]
            volatility = np.random.uniform(0.002, 0.008)
            
            open_price = close * (1 + np.random.normal(0, volatility))
            high = max(open_price, close) * (1 + abs(np.random.normal(0, volatility)))
            low = min(open_price, close) * (1 - abs(np.random.normal(0, volatility)))
            volume = np.random.uniform(1_000_000, 10_000_000)
            
            # Calculate timestamp based on timeframe
            bar_time = now - timedelta(minutes=lookback - i)
            
            data.append({
                'timestamp': bar_time,
                'open': open_price,
                'high': high,
                'low': low,
                'close': close,
                'volume': volume
            })
        
        df = pd.DataFrame(data)
        df.set_index('timestamp', inplace=True)
        return df
    
    async def subscribe(
        self, 
        symbol: str, 
        timeframe: str, 
        on_bar: Callable[[dict], None]
    ) -> AsyncIterator[dict]:
        """Stream mock real-time bars."""
        base_price = self.base_prices.get(symbol, 100.0)
        current_price = base_price
        
        while True:
            # Generate new bar every second (simulating real-time)
            await asyncio.sleep(1.0)
            
            # Random walk
            change = np.random.normal(0.0001, 0.01)
            current_price *= (1 + change)
            
            volatility = np.random.uniform(0.001, 0.005)
            open_price = current_price * (1 + np.random.normal(0, volatility))
            high = max(open_price, current_price) * (1 + abs(np.random.normal(0, volatility)))
            low = min(open_price, current_price) * (1 - abs(np.random.normal(0, volatility)))
            volume = np.random.uniform(100_000, 1_000_000)
            
            bar = {
                'timestamp': datetime.now().isoformat(),
                'symbol': symbol,
                'open': round(open_price, 2),
                'high': round(high, 2),
                'low': round(low, 2),
                'close': round(current_price, 2),
                'volume': int(volume)
            }
            
            # Only yield the bar once (don't call on_bar to avoid duplicates)
            yield bar
    
    def get_earnings(self, symbol: str, start: date, end: date) -> list[dict]:
        """Generate mock earnings events."""
        events = []
        current = start
        
        # Generate quarterly earnings (roughly every 90 days)
        while current <= end:
            # Add some randomness to earnings dates
            event_date = current + timedelta(days=np.random.randint(0, 10))
            
            if event_date <= end:
                estimate = round(np.random.uniform(1.0, 3.0), 2)
                actual = round(estimate * np.random.uniform(0.90, 1.15), 2)
                surprise_pct = round(((actual - estimate) / estimate) * 100, 2)
                
                events.append({
                    'symbol': symbol,
                    'date': event_date.isoformat(),
                    'estimate': estimate,
                    'actual': actual,
                    'surprise_pct': surprise_pct
                })
            
            current += timedelta(days=90)
        
        return events
    
    def get_current_price(self, symbol: str) -> float:
        """Get current mock price for a symbol."""
        return self.base_prices.get(symbol, 100.0)
