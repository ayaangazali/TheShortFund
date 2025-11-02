"""Base class for trading agents."""
from abc import ABC, abstractmethod
from typing import Optional
import pandas as pd
from utils.schema import Signal, SignalContext


class BaseAgent(ABC):
    """Abstract base class for trading agents."""
    
    def __init__(self, name: str):
        """Initialize agent."""
        self.name = name
    
    @abstractmethod
    def generate_signal(
        self, 
        symbol: str, 
        ohlc: pd.DataFrame,
        timeframe: str = "1m"
    ) -> Signal:
        """
        Generate a trading signal.
        
        Args:
            symbol: Stock symbol
            ohlc: DataFrame with OHLC data
            timeframe: Timeframe string
            
        Returns:
            Signal object
        """
        pass
    
    def _create_signal(
        self,
        symbol: str,
        side: str,
        entry: Optional[float] = None,
        stop_loss: Optional[float] = None,
        take_profit: Optional[float] = None,
        confidence: Optional[float] = None,
        context: Optional[SignalContext] = None,
        explain: Optional[str] = None
    ) -> Signal:
        """Helper to create a Signal object."""
        return Signal(
            agent=self.name,
            symbol=symbol,
            side=side,
            entry=entry,
            stop_loss=stop_loss,
            take_profit=take_profit,
            confidence=confidence,
            context=context,
            explain=explain
        )
    
    def validate_data(self, ohlc: pd.DataFrame, min_bars: int = 50) -> bool:
        """Validate that we have enough data."""
        return len(ohlc) >= min_bars and not ohlc.empty
