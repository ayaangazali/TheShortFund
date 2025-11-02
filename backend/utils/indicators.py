"""Technical indicators for trading strategies."""
import pandas as pd
import numpy as np


def ema(series: pd.Series, n: int) -> pd.Series:
    """Calculate Exponential Moving Average."""
    return series.ewm(span=n, adjust=False).mean()


def rsi(series: pd.Series, n: int = 14) -> pd.Series:
    """Calculate Relative Strength Index."""
    delta = series.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=n).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=n).mean()
    
    rs = gain / loss
    rsi_values = 100 - (100 / (1 + rs))
    return rsi_values


def atr(ohlc: pd.DataFrame, n: int = 14) -> pd.Series:
    """Calculate Average True Range."""
    high = ohlc['high']
    low = ohlc['low']
    close = ohlc['close']
    
    tr1 = high - low
    tr2 = abs(high - close.shift())
    tr3 = abs(low - close.shift())
    
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    atr_values = tr.rolling(window=n).mean()
    return atr_values


def vwap(ohlc: pd.DataFrame) -> pd.Series:
    """Calculate Volume Weighted Average Price."""
    typical_price = (ohlc['high'] + ohlc['low'] + ohlc['close']) / 3
    return (typical_price * ohlc['volume']).cumsum() / ohlc['volume'].cumsum()


def macd_hist(close: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.Series:
    """Calculate MACD Histogram."""
    ema_fast = ema(close, fast)
    ema_slow = ema(close, slow)
    macd_line = ema_fast - ema_slow
    signal_line = ema(macd_line, signal)
    histogram = macd_line - signal_line
    return histogram


def bollinger_bands(series: pd.Series, n: int = 20, std: float = 2.0) -> tuple[pd.Series, pd.Series, pd.Series]:
    """Calculate Bollinger Bands."""
    middle = series.rolling(window=n).mean()
    std_dev = series.rolling(window=n).std()
    upper = middle + (std_dev * std)
    lower = middle - (std_dev * std)
    return upper, middle, lower


def stochastic(ohlc: pd.DataFrame, k_period: int = 14, d_period: int = 3) -> tuple[pd.Series, pd.Series]:
    """Calculate Stochastic Oscillator."""
    low_min = ohlc['low'].rolling(window=k_period).min()
    high_max = ohlc['high'].rolling(window=k_period).max()
    
    k = 100 * ((ohlc['close'] - low_min) / (high_max - low_min))
    d = k.rolling(window=d_period).mean()
    
    return k, d


def adx(ohlc: pd.DataFrame, n: int = 14) -> pd.Series:
    """Calculate Average Directional Index."""
    high = ohlc['high']
    low = ohlc['low']
    close = ohlc['close']
    
    plus_dm = high.diff()
    minus_dm = -low.diff()
    
    plus_dm[plus_dm < 0] = 0
    minus_dm[minus_dm < 0] = 0
    
    tr = atr(ohlc, 1)
    
    plus_di = 100 * (plus_dm.rolling(window=n).mean() / tr)
    minus_di = 100 * (minus_dm.rolling(window=n).mean() / tr)
    
    dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
    adx_values = dx.rolling(window=n).mean()
    
    return adx_values
