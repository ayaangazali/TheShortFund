"""EventEdge Agent - Earnings-based event trading."""
import pandas as pd
from datetime import datetime, timedelta, date
from typing import Optional, Dict
from .base import BaseAgent
from utils.schema import Signal, SignalContext, EventCheck
from utils.indicators import ema, atr


class EventEdgeAgent(BaseAgent):
    """
    EventEdge: Earnings-based event trading agent.
    
    Logic:
    - Pre-ER: if 10-day return > +5% & price > EMA20 → avoid new longs 2d pre-ER
    - Post-ER continuation: ER day close up >2% AND > 20-day high
      → buy next open; SL 2×ATR; TP 3×ATR or 10 days
    """
    
    def __init__(self):
        """Initialize EventEdge agent."""
        super().__init__("EventEdge")
        self.pre_er_days = 2
        self.post_er_hold_days = 10
    
    def generate_signal(
        self, 
        symbol: str, 
        ohlc: pd.DataFrame,
        earnings_event: Optional[Dict] = None,
        timeframe: str = "1d"
    ) -> Signal:
        """Generate EventEdge signal."""
        if not self.validate_data(ohlc, min_bars=30):
            return self._create_signal(symbol, "none", explain="Insufficient data")
        
        if not earnings_event:
            return self._create_signal(
                symbol, 
                "none", 
                explain="No earnings event provided"
            )
        
        # Calculate indicators
        close = ohlc['close']
        ema20 = ema(close, 20)
        atr_14 = atr(ohlc, 14)
        
        current_price = close.iloc[-1]
        current_ema20 = ema20.iloc[-1]
        current_atr = atr_14.iloc[-1]
        
        # Get earnings date
        try:
            er_date = datetime.fromisoformat(earnings_event['date']).date()
        except:
            return self._create_signal(symbol, "none", explain="Invalid earnings date")
        
        today = datetime.now().date()
        days_until_er = (er_date - today).days
        
        context = SignalContext(
            ema20=round(current_ema20, 2),
            atr=round(current_atr, 2),
            price=round(current_price, 2)
        )
        
        # Pre-earnings check
        if 0 < days_until_er <= self.pre_er_days:
            # Calculate 10-day return
            if len(close) >= 10:
                price_10d_ago = close.iloc[-10]
                return_10d = ((current_price - price_10d_ago) / price_10d_ago) * 100
                
                if return_10d > 5.0 and current_price > current_ema20:
                    explain = (
                        f"Pre-ER avoid: {days_until_er}d until earnings, "
                        f"10d return={return_10d:.1f}% (>5%), price>{current_ema20:.2f} EMA20. "
                        "Avoid new longs."
                    )
                    return self._create_signal(
                        symbol=symbol,
                        side="none",
                        context=context,
                        explain=explain
                    )
        
        # Post-earnings continuation
        # Check if earnings was recent (within last 2 days)
        if -2 <= days_until_er <= 0:
            # Get ER day data if available
            if 'actual' in earnings_event and 'estimate' in earnings_event:
                surprise_pct = earnings_event.get('surprise_pct', 0)
                
                # Check if ER day close was up >2%
                if len(close) >= 2:
                    er_day_close = close.iloc[-1] if days_until_er == 0 else close.iloc[-2]
                    er_day_open = ohlc['open'].iloc[-1] if days_until_er == 0 else ohlc['open'].iloc[-2]
                    er_day_change = ((er_day_close - er_day_open) / er_day_open) * 100
                    
                    # Check 20-day high
                    high_20d = ohlc['high'].iloc[-20:].max() if len(ohlc) >= 20 else ohlc['high'].max()
                    
                    if er_day_change > 2.0 and er_day_close > high_20d:
                        sl = current_price - (2.0 * current_atr)
                        tp = current_price + (3.0 * current_atr)
                        
                        explain = (
                            f"Post-ER continuation: ER day up {er_day_change:.1f}% (>2%), "
                            f"broke 20d high={high_20d:.2f}. Surprise={surprise_pct:.1f}%. "
                            f"Buy signal. SL={sl:.2f}, TP={tp:.2f}."
                        )
                        
                        return self._create_signal(
                            symbol=symbol,
                            side="long",
                            entry=current_price,
                            stop_loss=sl,
                            take_profit=tp,
                            confidence=0.85,
                            context=context,
                            explain=explain
                        )
        
        # Default: no signal
        explain = f"No event signal: {abs(days_until_er)}d from earnings, no setup"
        return self._create_signal(
            symbol=symbol,
            side="none",
            context=context,
            explain=explain
        )
    
    def check_event(
        self, 
        symbol: str, 
        ohlc: pd.DataFrame,
        event_date: date
    ) -> EventCheck:
        """
        Check what to do around an earnings event.
        
        Returns:
            EventCheck with recommendation
        """
        if not self.validate_data(ohlc, min_bars=20):
            return EventCheck(
                symbol=symbol,
                event_date=event_date,
                recommendation="none",
                reason="Insufficient data",
                days_until=0
            )
        
        today = datetime.now().date()
        days_until = (event_date - today).days
        
        close = ohlc['close']
        current_price = close.iloc[-1]
        
        # Pre-earnings
        if 0 < days_until <= self.pre_er_days:
            if len(close) >= 10:
                price_10d_ago = close.iloc[-10]
                return_10d = ((current_price - price_10d_ago) / price_10d_ago) * 100
                
                if return_10d > 5.0:
                    return EventCheck(
                        symbol=symbol,
                        event_date=event_date,
                        recommendation="avoid",
                        reason=f"Strong run-up ({return_10d:.1f}%) before earnings",
                        days_until=days_until
                    )
        
        # Wait period
        if days_until > self.pre_er_days:
            return EventCheck(
                symbol=symbol,
                event_date=event_date,
                recommendation="wait",
                reason=f"Monitor {days_until} days before earnings",
                days_until=days_until
            )
        
        # Post-earnings
        if days_until < 0:
            return EventCheck(
                symbol=symbol,
                event_date=event_date,
                recommendation="wait",
                reason="Post-earnings, check for continuation setup",
                days_until=abs(days_until)
            )
        
        return EventCheck(
            symbol=symbol,
            event_date=event_date,
            recommendation="none",
            reason="No specific recommendation",
            days_until=days_until
        )
