"""WhyBuy Explainer Agent - Provides clear explanations for signals."""
from typing import Optional
import pandas as pd
from .base import BaseAgent
from utils.schema import Signal, SignalContext
from utils.indicators import ema, rsi, atr, vwap, macd_hist


class WhyBuyAgent(BaseAgent):
    """
    WhyBuy: Explanation agent for trading signals.
    
    Provides 1-2 line explanations using indicator values.
    Enhanced with optional Swarms AI integration for deeper insights.
    """
    
    def __init__(self, use_swarms: bool = True):
        """Initialize WhyBuy agent."""
        super().__init__("WhyBuy")
        self.use_swarms = use_swarms
        self._swarms_analyzer = None
        
        if use_swarms:
            try:
                from utils.swarms_integration import get_swarms_analyzer
                self._swarms_analyzer = get_swarms_analyzer()
            except Exception as e:
                print(f"Swarms integration unavailable: {e}")
                self.use_swarms = False
    
    def generate_signal(
        self, 
        symbol: str, 
        ohlc: pd.DataFrame,
        timeframe: str = "1m"
    ) -> Signal:
        """This agent doesn't generate signals, only explains them."""
        return self._create_signal(
            symbol=symbol,
            side="none",
            explain="WhyBuy is an explanation-only agent"
        )
    
    def explain_pulsetrade(
        self,
        symbol: str,
        ohlc: pd.DataFrame,
        signal: Signal
    ) -> str:
        """Explain a PulseTrade signal."""
        if signal.side == "none":
            return signal.explain or "No trade signal generated"
        
        ctx = signal.context
        if not ctx:
            return "No context available"
        
        side_text = "Long" if signal.side == "long" else "Short"
        
        explanation = (
            f"{side_text}: "
            f"EMA9={ctx.ema9:.2f} {'>' if signal.side == 'long' else '<'} EMA21={ctx.ema21:.2f}, "
            f"Price={ctx.price:.2f} {'>' if signal.side == 'long' else '<'} VWAP={ctx.vwap:.2f}, "
            f"RSI={ctx.rsi:.0f}. "
            f"Risk: ATR={ctx.atr:.2f} ⇒ SL={signal.stop_loss:.2f}, TP={signal.take_profit:.2f}."
        )
        
        return explanation
    
    def explain_swingsage(
        self,
        symbol: str,
        ohlc: pd.DataFrame,
        signal: Signal
    ) -> str:
        """Explain a SwingSage signal."""
        if signal.side == "none":
            return signal.explain or "No swing setup"
        
        ctx = signal.context
        if not ctx:
            return "No context available"
        
        explanation = (
            f"Swing Long: "
            f"Uptrend (Price={ctx.price:.2f} > EMA50={ctx.ema50:.2f}), "
            f"Momentum (MACD hist={ctx.macd_hist:.4f} > 0), "
            f"Pullback (RSI={ctx.rsi:.0f}). "
            f"SL={signal.stop_loss:.2f}, TP={signal.take_profit:.2f}."
        )
        
        return explanation
    
    def explain_eventedge(
        self,
        symbol: str,
        signal: Signal,
        event_info: Optional[dict] = None
    ) -> str:
        """Explain an EventEdge signal."""
        if signal.side == "none":
            return signal.explain or "No event-based setup"
        
        ctx = signal.context
        event_text = ""
        
        if event_info:
            surprise = event_info.get('surprise_pct', 0)
            event_text = f"Earnings surprise: {surprise:+.1f}%. "
        
        explanation = (
            f"Event-Based Long: "
            f"{event_text}"
            f"Post-ER momentum, broke resistance. "
            f"Price={ctx.price:.2f}, SL={signal.stop_loss:.2f}, TP={signal.take_profit:.2f}."
        )
        
        return explanation
    
    def explain_generic(self, signal: Signal) -> str:
        """Provide a generic explanation for any signal."""
        if signal.explain:
            return signal.explain
        
        if signal.side == "none":
            return "No trading signal at this time."
        
        side_text = "Buy" if signal.side == "long" else "Sell"
        
        parts = [f"{side_text} signal for {signal.symbol}"]
        
        if signal.entry:
            parts.append(f"Entry: ${signal.entry:.2f}")
        
        if signal.stop_loss:
            parts.append(f"Stop: ${signal.stop_loss:.2f}")
        
        if signal.take_profit:
            parts.append(f"Target: ${signal.take_profit:.2f}")
        
        if signal.confidence:
            parts.append(f"Confidence: {signal.confidence*100:.0f}%")
        
        return ". ".join(parts) + "."
    
    def enhance_signal(self, signal: Signal, ohlc: pd.DataFrame) -> Signal:
        """
        Enhance a signal with better explanation.
        
        Args:
            signal: Original signal
            ohlc: OHLC data
            
        Returns:
            Signal with enhanced explanation
        """
        if not signal.explain or signal.explain == "":
            if signal.agent == "PulseTrade":
                signal.explain = self.explain_pulsetrade(signal.symbol, ohlc, signal)
            elif signal.agent == "SwingSage":
                signal.explain = self.explain_swingsage(signal.symbol, ohlc, signal)
            elif signal.agent == "EventEdge":
                signal.explain = self.explain_eventedge(signal.symbol, signal)
            else:
                signal.explain = self.explain_generic(signal)
        
        return signal
