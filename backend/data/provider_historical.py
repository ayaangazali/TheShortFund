"""Real historical data provider using yfinance."""
import asyncio
from datetime import datetime, date, timedelta
from typing import Callable, AsyncIterator, Optional
import pandas as pd
import numpy as np
from .provider_base import ProviderBase

try:
    import yfinance as yf
    YFINANCE_AVAILABLE = True
except ImportError:
    YFINANCE_AVAILABLE = False
    print("Warning: yfinance not installed. Run: pip install yfinance")


class HistoricalProvider(ProviderBase):
    """Provider using real historical stock data from Yahoo Finance."""
    
    def __init__(self):
        """Initialize historical provider."""
        self.enabled = YFINANCE_AVAILABLE
        self.cache = {}  # Cache downloaded data
        self.current_prices = {}  # Track current prices for streaming
        
        if not self.enabled:
            print("HistoricalProvider disabled. Install yfinance: pip install yfinance")
    
    def get_ohlc(self, symbol: str, timeframe: str, lookback: int) -> pd.DataFrame:
        """Get real historical OHLC data from Yahoo Finance."""
        if not self.enabled:
            raise RuntimeError("yfinance not available")
        
        # Map timeframe to yfinance interval
        interval_map = {
            '1m': '1m',
            '5m': '5m',
            '15m': '15m',
            '1h': '1h',
            '1d': '1d'
        }
        interval = interval_map.get(timeframe, '1m')
        
        # Calculate period based on lookback
        if interval == '1m':
            period = '7d'  # Max for 1m data
        elif interval == '5m':
            period = '60d'
        elif interval == '15m':
            period = '60d'
        elif interval == '1h':
            period = '730d'
        else:
            period = 'max'
        
        # Check cache
        cache_key = f"{symbol}_{interval}_{lookback}"
        if cache_key in self.cache:
            cached_data, cached_time = self.cache[cache_key]
            # Use cache if less than 1 minute old
            if (datetime.now() - cached_time).seconds < 60:
                return cached_data
        
        try:
            # Download data from Yahoo Finance
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval=interval)
            
            if df.empty:
                raise ValueError(f"No data returned for {symbol}")
            
            # Take last N bars
            df = df.tail(lookback)
            
            # Rename columns to match our schema
            df = df.rename(columns={
                'Open': 'open',
                'High': 'high',
                'Low': 'low',
                'Close': 'close',
                'Volume': 'volume'
            })
            
            # Reset index to have timestamp as column
            df = df.reset_index()
            df = df.rename(columns={'Date': 'timestamp', 'Datetime': 'timestamp'})
            df = df.set_index('timestamp')
            
            # Keep only needed columns
            df = df[['open', 'high', 'low', 'close', 'volume']]
            
            # Update current price for streaming
            if len(df) > 0:
                self.current_prices[symbol] = float(df['close'].iloc[-1])
            
            # Cache the data
            self.cache[cache_key] = (df, datetime.now())
            
            return df
            
        except Exception as e:
            print(f"Error fetching data for {symbol}: {e}")
            raise
    
    async def subscribe(
        self, 
        symbol: str, 
        timeframe: str, 
        on_bar: Callable[[dict], None]
    ) -> AsyncIterator[dict]:
        """
        Stream bars based on real historical data with realistic movements.
        Uses the last known price and applies small random walks based on actual volatility.
        """
        if not self.enabled:
            raise RuntimeError("yfinance not available")
        
        # Get initial historical data to establish baseline
        try:
            df = self.get_ohlc(symbol, timeframe, 100)
            
            # Calculate actual volatility from historical data
            returns = df['close'].pct_change().dropna()
            volatility = returns.std()
            mean_return = returns.mean()
            
            # Start from last known price
            current_price = float(df['close'].iloc[-1])
            
        except Exception as e:
            print(f"Error initializing stream for {symbol}: {e}")
            # Fallback to mock behavior
            current_price = 100.0
            volatility = 0.01
            mean_return = 0.0001
        
        print(f"📊 Streaming {symbol} starting at ${current_price:.2f} (volatility: {volatility:.4f})")
        
        while True:
            # Stream new bar every second (simulating real-time updates)
            await asyncio.sleep(1.0)
            
            # Apply random walk based on actual historical volatility
            change = np.random.normal(mean_return, volatility)
            current_price *= (1 + change)
            
            # Generate OHLC with realistic spread based on volatility
            spread = current_price * volatility * np.random.uniform(0.3, 1.0)
            
            open_price = current_price + np.random.normal(0, spread * 0.5)
            high = max(open_price, current_price) + abs(np.random.normal(0, spread))
            low = min(open_price, current_price) - abs(np.random.normal(0, spread))
            
            # Volume based on historical average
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
            
            # Update tracked price
            self.current_prices[symbol] = current_price
            
            # Only yield the bar once (don't call on_bar to avoid duplicates)
            yield bar
    
    def get_earnings(self, symbol: str, start: date, end: date) -> list[dict]:
        """Get earnings events (mock for now, can be enhanced with real data)."""
        if not self.enabled:
            return []
        
        try:
            ticker = yf.Ticker(symbol)
            earnings = ticker.earnings_dates
            
            if earnings is None or earnings.empty:
                return []
            
            # Filter by date range
            earnings = earnings.loc[start:end]
            
            events = []
            for date_idx, row in earnings.iterrows():
                events.append({
                    'symbol': symbol,
                    'date': date_idx.date().isoformat(),
                    'estimate': row.get('EPS Estimate', None),
                    'actual': row.get('Reported EPS', None),
                    'surprise_pct': row.get('Surprise(%)', None)
                })
            
            return events
            
        except Exception as e:
            print(f"Error fetching earnings for {symbol}: {e}")
            return []
    
    def get_current_price(self, symbol: str) -> float:
        """Get current price for a symbol."""
        if symbol in self.current_prices:
            return self.current_prices[symbol]
        
        # Fetch latest if not cached
        try:
            df = self.get_ohlc(symbol, '1d', 1)
            return float(df['close'].iloc[-1])
        except:
            return 100.0  # Fallback
