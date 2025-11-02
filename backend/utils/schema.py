"""Pydantic models for API requests and responses."""
from datetime import datetime, date
from typing import Optional, Literal
from pydantic import BaseModel, Field


# Market Data Models
class OHLCBar(BaseModel):
    """OHLC bar data."""
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


class OHLCRequest(BaseModel):
    """Request for OHLC data."""
    symbol: str
    timeframe: str = "1m"
    lookback: int = 400


# Signal Models
class SignalContext(BaseModel):
    """Context data for a signal."""
    ema9: Optional[float] = None
    ema21: Optional[float] = None
    ema20: Optional[float] = None
    ema50: Optional[float] = None
    rsi: Optional[float] = None
    atr: Optional[float] = None
    vwap: Optional[float] = None
    macd_hist: Optional[float] = None
    price: Optional[float] = None


class Signal(BaseModel):
    """Trading signal."""
    agent: str
    symbol: str
    side: Literal["long", "short", "none"]
    entry: Optional[float] = None
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    confidence: Optional[float] = None
    context: Optional[SignalContext] = None
    explain: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)


class SignalRequest(BaseModel):
    """Request for signal generation."""
    symbol: str
    timeframe: str = "1m"


class ScanRequest(BaseModel):
    """Request for scanning multiple symbols."""
    universe: list[str] = Field(default=["SPY", "QQQ", "AAPL", "MSFT", "GOOGL"])


# Trading Models
class OrderRequest(BaseModel):
    """Paper trading order request."""
    symbol: str
    side: Literal["long", "short"]
    qty: float
    entry: float
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    agent: str = "manual"


class Position(BaseModel):
    """Current position."""
    id: int
    symbol: str
    side: Literal["long", "short"]
    qty: float
    entry: float
    current_price: float
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    pnl: float
    pnl_pct: float
    bars_held: int
    opened_at: datetime


class Trade(BaseModel):
    """Closed trade."""
    id: int
    symbol: str
    side: Literal["long", "short"]
    qty: float
    entry: float
    exit: float
    pnl: float
    r_multiple: float
    agent: str
    opened_at: datetime
    closed_at: datetime


class PnLSummary(BaseModel):
    """P&L summary."""
    today: float
    week: float
    total_trades: int
    win_rate: float
    avg_r: float
    daily_r: float


# Event Models
class EarningsEvent(BaseModel):
    """Earnings event."""
    symbol: str
    date: date
    estimate: Optional[float] = None
    actual: Optional[float] = None
    surprise_pct: Optional[float] = None


class EventCheck(BaseModel):
    """Event-based trading check."""
    symbol: str
    event_date: date
    recommendation: Literal["avoid", "wait", "buy", "sell", "none"]
    reason: str
    days_until: int


# Backtest Models
class BacktestRequest(BaseModel):
    """Backtest request."""
    symbol: str
    from_date: date
    to_date: date
    timeframe: str = "1m"


class BacktestResult(BaseModel):
    """Backtest results."""
    total_trades: int
    win_rate: float
    avg_r: float
    max_dd: float
    sharpe: float
    total_return: float
    equity_curve: list[float]


# API Response Models
class APIResponse(BaseModel):
    """Standard API response."""
    status: Literal["ok", "error"]
    data: Optional[dict] = None
    error: Optional[str] = None


class ScanResult(BaseModel):
    """Scan result for a symbol."""
    symbol: str
    signal: Signal
    backtest: Optional[BacktestResult] = None
    sparkline: list[float] = Field(default_factory=list)
