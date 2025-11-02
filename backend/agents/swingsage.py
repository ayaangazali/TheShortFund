"""SwingSage Agent - 1-3 week swing trading."""
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional
from .base import BaseAgent
from utils.schema import Signal, SignalContext
from utils.indicators import ema, rsi, atr, macd_hist


class SwingSageAgent(BaseAgent):
    """
    SwingSage: 1-3 week swing trading agent.
    
    Logic:
    - Trend filter: price > EMA50 AND EMA20 > EMA50
    - Momentum: MACD histogram crosses above 0
    - Pullback: RSI(14) within 40-55
    - Exit: trailing stop 2×ATR, time stop 20 bars
    - Skip earnings ±3 days
    """
    
    def __init__(self):
        """Initialize SwingSage agent."""
        super().__init__("SwingSage")
        self.time_stop_bars = 20
        self.earnings_buffer_days = 3
    
    def generate_signal(
        self, 
        symbol: str, 
        ohlc: pd.DataFrame,
        timeframe: str = "1d",
        earnings_dates: Optional[list] = None
    ) -> Signal:
        """Generate SwingSage signal."""
        if not self.validate_data(ohlc, min_bars=100):
            return self._create_signal(symbol, "none", explain="Insufficient data")
        
        # Check earnings blackout
        if earnings_dates and self._is_near_earnings(earnings_dates):
            return self._create_signal(
                symbol, 
                "none", 
                explain=f"Within {self.earnings_buffer_days} days of earnings"
            )
        
        # Calculate indicators
        close = ohlc['close']
        ema20 = ema(close, 20)
        ema50 = ema(close, 50)
        rsi_14 = rsi(close, 14)
        atr_14 = atr(ohlc, 14)
        macd_h = macd_hist(close)
        
        # Get latest values
        current_price = close.iloc[-1]
        current_ema20 = ema20.iloc[-1]
        current_ema50 = ema50.iloc[-1]
        current_rsi = rsi_14.iloc[-1]
        current_atr = atr_14.iloc[-1]
        current_macd = macd_h.iloc[-1]
        prev_macd = macd_h.iloc[-2] if len(macd_h) > 1 else 0
        
        # Create context
        context = SignalContext(
            ema20=round(current_ema20, 2),
            ema50=round(current_ema50, 2),
            rsi=round(current_rsi, 2),
            atr=round(current_atr, 2),
            macd_hist=round(current_macd, 4),
            price=round(current_price, 2)
        )
        
        # Check trend filter
        trend_up = current_price > current_ema50 and current_ema20 > current_ema50
        
        # Check MACD histogram crossover
        macd_cross_up = prev_macd < 0 and current_macd > 0
        
        # Check RSI pullback
        rsi_in_range = 40 <= current_rsi <= 55
        
        # Long signal
        if trend_up and macd_cross_up and rsi_in_range:
            sl = current_price - (2.0 * current_atr)
            tp = current_price + (3.0 * current_atr)
            
            explain = (
                f"Swing setup: Price>{current_ema50:.2f} (EMA50), "
                f"EMA20>{current_ema50:.2f}, MACD hist crossed 0 ({prev_macd:.4f}→{current_macd:.4f}), "
                f"RSI={current_rsi:.0f} pullback. SL={sl:.2f}, TP={tp:.2f}."
            )
            
            return self._create_signal(
                symbol=symbol,
                side="long",
                entry=current_price,
                stop_loss=sl,
                take_profit=tp,
                confidence=0.80,
                context=context,
                explain=explain
            )
        
        # No signal - provide reason
        reasons = []
        if not trend_up:
            reasons.append(f"trend not up (price={current_price:.2f}, EMA50={current_ema50:.2f})")
        if not macd_cross_up:
            reasons.append(f"no MACD cross (prev={prev_macd:.4f}, curr={current_macd:.4f})")
        if not rsi_in_range:
            reasons.append(f"RSI={current_rsi:.0f} not 40-55")
        
        explain = "No signal: " + ", ".join(reasons)
        
        return self._create_signal(
            symbol=symbol,
            side="none",
            context=context,
            explain=explain
        )
    
    def _is_near_earnings(self, earnings_dates: list) -> bool:
        """Check if we're within buffer days of earnings."""
        today = datetime.now().date()
        
        for er_date_str in earnings_dates:
            try:
                er_date = datetime.fromisoformat(er_date_str).date()
                days_diff = abs((er_date - today).days)
                
                if days_diff <= self.earnings_buffer_days:
                    return True
            except:
                continue
        
        return False
