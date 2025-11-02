"""PulseTrade Agent - 1-5 minute day trading."""
import pandas as pd
from typing import Optional
from .base import BaseAgent
from utils.schema import Signal, SignalContext
from utils.indicators import ema, rsi, atr, vwap


class PulseTradeAgent(BaseAgent):
    """
    PulseTrade: 1-5 minute day trading agent.
    
    Logic:
    - Long: EMA9 > EMA21 AND price > VWAP AND 45 <= RSI <= 65
    - Short: EMA9 < EMA21 AND price < VWAP AND 35 <= RSI <= 55
    - SL: 1 × ATR(14)
    - TP: 1.5 × ATR(14)
    - Time stop: 8 bars
    """
    
    def __init__(self):
        """Initialize PulseTrade agent."""
        super().__init__("PulseTrade")
        self.time_stop_bars = 8
    
    def generate_signal(
        self, 
        symbol: str, 
        ohlc: pd.DataFrame,
        timeframe: str = "1m"
    ) -> Signal:
        """Generate PulseTrade signal."""
        if not self.validate_data(ohlc, min_bars=50):
            return self._create_signal(symbol, "none", explain="Insufficient data")
        
        # Calculate indicators
        close = ohlc['close']
        ema9 = ema(close, 9)
        ema21 = ema(close, 21)
        rsi_14 = rsi(close, 14)
        atr_14 = atr(ohlc, 14)
        vwap_val = vwap(ohlc)
        
        # Get latest values
        current_price = close.iloc[-1]
        current_ema9 = ema9.iloc[-1]
        current_ema21 = ema21.iloc[-1]
        current_rsi = rsi_14.iloc[-1]
        current_atr = atr_14.iloc[-1]
        current_vwap = vwap_val.iloc[-1]
        
        # Create context
        context = SignalContext(
            ema9=round(current_ema9, 2),
            ema21=round(current_ema21, 2),
            rsi=round(current_rsi, 2),
            atr=round(current_atr, 2),
            vwap=round(current_vwap, 2),
            price=round(current_price, 2)
        )
        
        # Long signal
        if (current_ema9 > current_ema21 and 
            current_price > current_vwap and 
            45 <= current_rsi <= 65):
            
            sl = current_price - (1.0 * current_atr)
            tp = current_price + (1.5 * current_atr)
            
            explain = (
                f"Trend up (EMA9>{current_ema9:.2f} > EMA21={current_ema21:.2f}), "
                f"price>{current_vwap:.2f} VWAP, RSI={current_rsi:.0f}. "
                f"ATR={current_atr:.2f} ⇒ SL={sl:.2f}, TP={tp:.2f}."
            )
            
            return self._create_signal(
                symbol=symbol,
                side="long",
                entry=current_price,
                stop_loss=sl,
                take_profit=tp,
                confidence=0.75,
                context=context,
                explain=explain
            )
        
        # Short signal
        elif (current_ema9 < current_ema21 and 
              current_price < current_vwap and 
              35 <= current_rsi <= 55):
            
            sl = current_price + (1.0 * current_atr)
            tp = current_price - (1.5 * current_atr)
            
            explain = (
                f"Trend down (EMA9={current_ema9:.2f} < EMA21={current_ema21:.2f}), "
                f"price<{current_vwap:.2f} VWAP, RSI={current_rsi:.0f}. "
                f"ATR={current_atr:.2f} ⇒ SL={sl:.2f}, TP={tp:.2f}."
            )
            
            return self._create_signal(
                symbol=symbol,
                side="short",
                entry=current_price,
                stop_loss=sl,
                take_profit=tp,
                confidence=0.75,
                context=context,
                explain=explain
            )
        
        # No signal
        else:
            reason_parts = []
            if not (current_ema9 > current_ema21):
                reason_parts.append("EMA not aligned")
            if not (current_price > current_vwap or current_price < current_vwap):
                reason_parts.append("price near VWAP")
            if not (45 <= current_rsi <= 65 or 35 <= current_rsi <= 55):
                reason_parts.append(f"RSI={current_rsi:.0f} out of range")
            
            explain = "No signal: " + ", ".join(reason_parts)
            
            return self._create_signal(
                symbol=symbol,
                side="none",
                context=context,
                explain=explain
            )
