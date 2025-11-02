"""Risk management module."""
from datetime import datetime, date
from typing import Optional
from utils.config import config


class RiskManager:
    """Risk management for paper trading."""
    
    def __init__(
        self,
        max_risk_per_trade: float = None,
        daily_loss_limit: float = None,
        max_positions_per_symbol: int = None
    ):
        """Initialize risk manager."""
        self.max_risk_per_trade = max_risk_per_trade or config.MAX_RISK_PER_TRADE
        self.daily_loss_limit = daily_loss_limit or config.DAILY_LOSS_LIMIT
        self.max_positions_per_symbol = max_positions_per_symbol or config.MAX_POSITIONS_PER_SYMBOL
        
        self.daily_r_count: float = 0.0
        self.current_date: date = date.today()
        self.daily_trades: list = []
    
    def check_trade_allowed(
        self,
        symbol: str,
        current_positions: dict,
        equity: float
    ) -> tuple[bool, Optional[str]]:
        """
        Check if a trade is allowed based on risk rules.
        
        Returns:
            (allowed: bool, reason: Optional[str])
        """
        # Check daily loss limit
        if self.daily_r_count <= self.daily_loss_limit:
            return False, f"Daily loss limit reached ({self.daily_r_count}R)"
        
        # Check max positions per symbol
        if symbol in current_positions:
            position_count = 1  # Already have a position
            if position_count >= self.max_positions_per_symbol:
                return False, f"Max positions per symbol reached for {symbol}"
        
        return True, None
    
    def calculate_position_size(
        self,
        equity: float,
        entry_price: float,
        stop_loss: float,
        max_risk_pct: Optional[float] = None
    ) -> float:
        """
        Calculate position size based on risk per trade.
        
        Args:
            equity: Current account equity
            entry_price: Entry price
            stop_loss: Stop loss price
            max_risk_pct: Max risk percentage (default from config)
            
        Returns:
            Position size (number of shares)
        """
        risk_pct = max_risk_pct or self.max_risk_per_trade
        risk_amount = equity * risk_pct
        
        price_risk = abs(entry_price - stop_loss)
        if price_risk == 0:
            return 0
        
        position_size = risk_amount / price_risk
        return round(position_size, 2)
    
    def record_trade(self, r_multiple: float):
        """Record a completed trade's R-multiple."""
        # Reset daily counter if new day
        today = date.today()
        if today != self.current_date:
            self.daily_r_count = 0.0
            self.daily_trades = []
            self.current_date = today
        
        self.daily_r_count += r_multiple
        self.daily_trades.append({
            'timestamp': datetime.now(),
            'r_multiple': r_multiple,
            'cumulative_r': self.daily_r_count
        })
    
    def get_daily_stats(self) -> dict:
        """Get daily trading statistics."""
        return {
            'date': self.current_date.isoformat(),
            'total_r': self.daily_r_count,
            'trades_count': len(self.daily_trades),
            'trades': self.daily_trades
        }
    
    def is_trading_allowed(self) -> bool:
        """Check if trading is allowed (not hit daily limit)."""
        return self.daily_r_count > self.daily_loss_limit
    
    def reset_daily(self):
        """Reset daily counters."""
        self.daily_r_count = 0.0
        self.daily_trades = []
        self.current_date = date.today()


# Global risk manager instance
risk_manager = RiskManager()
