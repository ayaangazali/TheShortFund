"""Simple vectorized backtesting module."""
from datetime import date
import pandas as pd
import numpy as np
from typing import Callable, Optional
from utils.schema import BacktestResult


class Backtester:
    """Simple vectorized backtester."""
    
    def __init__(self, initial_equity: float = 100_000):
        """Initialize backtester."""
        self.initial_equity = initial_equity
    
    def run(
        self,
        ohlc: pd.DataFrame,
        signal_func: Callable[[pd.DataFrame], pd.Series],
        stop_loss_atr: float = 1.0,
        take_profit_atr: float = 1.5,
        time_stop: Optional[int] = None,
        commission: float = 0.0
    ) -> BacktestResult:
        """
        Run a vectorized backtest.
        
        Args:
            ohlc: DataFrame with OHLC data
            signal_func: Function that returns Series of signals (1=long, -1=short, 0=none)
            stop_loss_atr: Stop loss in ATR multiples
            take_profit_atr: Take profit in ATR multiples
            time_stop: Maximum bars to hold
            commission: Commission per trade
            
        Returns:
            BacktestResult
        """
        # Get signals
        signals = signal_func(ohlc)
        
        # Initialize tracking arrays
        positions = np.zeros(len(ohlc))
        entries = np.zeros(len(ohlc))
        exits = np.zeros(len(ohlc))
        returns = np.zeros(len(ohlc))
        equity_curve = np.zeros(len(ohlc))
        
        equity = self.initial_equity
        in_position = False
        entry_price = 0
        entry_idx = 0
        position_side = 0
        
        # Simple simulation (not fully vectorized due to path dependency)
        for i in range(len(ohlc)):
            if not in_position:
                # Check for entry signal
                if signals.iloc[i] != 0:
                    in_position = True
                    entry_price = ohlc['close'].iloc[i]
                    entry_idx = i
                    position_side = signals.iloc[i]
                    positions[i] = position_side
                    entries[i] = entry_price
            else:
                # Check for exit
                should_exit = False
                exit_price = ohlc['close'].iloc[i]
                
                # Calculate P&L
                if position_side == 1:  # Long
                    pnl_pct = (exit_price - entry_price) / entry_price
                else:  # Short
                    pnl_pct = (entry_price - exit_price) / entry_price
                
                # Check stops
                bars_held = i - entry_idx
                
                # Time stop
                if time_stop and bars_held >= time_stop:
                    should_exit = True
                
                # Stop loss / Take profit (simplified)
                if abs(pnl_pct) >= (stop_loss_atr * 0.02):  # Rough approximation
                    if pnl_pct < 0:
                        should_exit = True  # Stop loss
                if pnl_pct >= (take_profit_atr * 0.02):
                    should_exit = True  # Take profit
                
                if should_exit:
                    # Close position
                    pnl = equity * pnl_pct - commission
                    equity += pnl
                    returns[i] = pnl
                    exits[i] = exit_price
                    in_position = False
                else:
                    positions[i] = position_side
            
            equity_curve[i] = equity
        
        # Calculate metrics
        trades = returns[returns != 0]
        total_trades = len(trades)
        
        if total_trades > 0:
            winning_trades = trades[trades > 0]
            win_rate = (len(winning_trades) / total_trades) * 100
            
            # Average R-multiple (simplified)
            avg_r = returns.sum() / (self.initial_equity * stop_loss_atr * 0.01) / total_trades
            
            # Max drawdown
            rolling_max = pd.Series(equity_curve).cummax()
            drawdown = (pd.Series(equity_curve) - rolling_max) / rolling_max
            max_dd = drawdown.min() * 100
            
            # Sharpe ratio
            if trades.std() > 0:
                sharpe = trades.mean() / trades.std() * np.sqrt(252)  # Annualized
            else:
                sharpe = 0
            
            # Total return
            total_return = ((equity - self.initial_equity) / self.initial_equity) * 100
        else:
            win_rate = 0
            avg_r = 0
            max_dd = 0
            sharpe = 0
            total_return = 0
        
        return BacktestResult(
            total_trades=total_trades,
            win_rate=win_rate,
            avg_r=avg_r,
            max_dd=max_dd,
            sharpe=sharpe,
            total_return=total_return,
            equity_curve=equity_curve.tolist()
        )
    
    def generate_signals_from_agent(
        self,
        agent,
        ohlc: pd.DataFrame
    ) -> pd.Series:
        """
        Generate signals from an agent for backtesting.
        
        Args:
            agent: Agent instance with generate_signal method
            ohlc: OHLC DataFrame
            
        Returns:
            Series of signals (1=long, -1=short, 0=none)
        """
        signals = pd.Series(0, index=ohlc.index)
        
        # This is a simplified version - in reality, you'd iterate
        # and call agent.generate_signal() for each bar
        # For now, return zeros (placeholder)
        
        return signals
