"""Paper trading simulator with stop-loss, take-profit, and time stops."""
from datetime import datetime
from typing import Optional, Literal
import pandas as pd
from utils.schema import OrderRequest, Position, Trade


class PaperTradingSimulator:
    """In-memory paper trading simulator."""
    
    def __init__(self, initial_equity: float = 100_000, db=None):
        """Initialize simulator."""
        self.initial_equity = initial_equity
        self.equity = initial_equity
        self.positions: dict[str, Position] = {}
        self.trades: list[Trade] = []
        self.position_id_counter = 1
        self.trade_id_counter = 1
        self.bars_held: dict[str, int] = {}
        self.db = db  # Optional database connection for persistence
    
    def execute_order(
        self, 
        order: OrderRequest, 
        current_price: Optional[float] = None
    ) -> dict:
        """
        Execute a paper order.
        
        Returns:
            dict with status and message
        """
        symbol = order.symbol
        
        # Check if position already exists
        if symbol in self.positions:
            return {
                "status": "error",
                "message": f"Position already exists for {symbol}"
            }
        
        # Use order entry price or current price
        entry_price = current_price if current_price else order.entry
        
        # Create position
        position = Position(
            id=self.position_id_counter,
            symbol=symbol,
            side=order.side,
            qty=order.qty,
            entry=entry_price,
            current_price=entry_price,
            stop_loss=order.stop_loss,
            take_profit=order.take_profit,
            pnl=0.0,
            pnl_pct=0.0,
            bars_held=0,
            opened_at=datetime.now()
        )
        
        self.positions[symbol] = position
        self.position_id_counter += 1
        self.bars_held[symbol] = 0
        
        return {
            "status": "ok",
            "message": f"Opened {order.side} position for {symbol}",
            "position": position
        }
    
    def update_positions(self, prices: dict[str, float]):
        """Update all positions with new prices."""
        for symbol, price in prices.items():
            if symbol in self.positions:
                position = self.positions[symbol]
                position.current_price = price
                
                # Calculate P&L
                if position.side == "long":
                    position.pnl = (price - position.entry) * position.qty
                    position.pnl_pct = ((price - position.entry) / position.entry) * 100
                else:  # short
                    position.pnl = (position.entry - price) * position.qty
                    position.pnl_pct = ((position.entry - price) / position.entry) * 100
                
                # Increment bars held
                self.bars_held[symbol] = self.bars_held.get(symbol, 0) + 1
                position.bars_held = self.bars_held[symbol]
    
    def check_exits(
        self, 
        time_stop: Optional[int] = None,
        agent: str = "manual"
    ) -> list[Trade]:
        """
        Check for stop-loss, take-profit, or time-based exits.
        
        Returns:
            List of closed trades
        """
        closed_trades = []
        symbols_to_close = []
        
        for symbol, position in self.positions.items():
            should_close = False
            exit_reason = ""
            
            # Check stop-loss
            if position.stop_loss:
                if position.side == "long" and position.current_price <= position.stop_loss:
                    should_close = True
                    exit_reason = "stop_loss"
                elif position.side == "short" and position.current_price >= position.stop_loss:
                    should_close = True
                    exit_reason = "stop_loss"
            
            # Check take-profit
            if not should_close and position.take_profit:
                if position.side == "long" and position.current_price >= position.take_profit:
                    should_close = True
                    exit_reason = "take_profit"
                elif position.side == "short" and position.current_price <= position.take_profit:
                    should_close = True
                    exit_reason = "take_profit"
            
            # Check time stop
            if not should_close and time_stop and position.bars_held >= time_stop:
                should_close = True
                exit_reason = "time_stop"
            
            if should_close:
                # Close position
                trade = self._close_position(symbol, position, agent, exit_reason)
                closed_trades.append(trade)
                symbols_to_close.append(symbol)
        
        # Remove closed positions
        for symbol in symbols_to_close:
            del self.positions[symbol]
            if symbol in self.bars_held:
                del self.bars_held[symbol]
        
        return closed_trades
    
    def close_position(
        self, 
        symbol: str, 
        agent: str = "manual",
        reason: str = "manual"
    ) -> Optional[Trade]:
        """Manually close a position."""
        if symbol not in self.positions:
            return None
        
        position = self.positions[symbol]
        trade = self._close_position(symbol, position, agent, reason)
        del self.positions[symbol]
        
        if symbol in self.bars_held:
            del self.bars_held[symbol]
        
        return trade
    
    def _close_position(
        self, 
        symbol: str, 
        position: Position, 
        agent: str,
        reason: str
    ) -> Trade:
        """Internal method to create a closed trade."""
        # Calculate R-multiple (assume 1 ATR risk)
        risk_amount = abs(position.entry - (position.stop_loss or position.entry))
        r_multiple = position.pnl / (risk_amount * position.qty) if risk_amount > 0 else 0
        
        # Update equity
        self.equity += position.pnl
        
        trade = Trade(
            id=self.trade_id_counter,
            symbol=symbol,
            side=position.side,
            qty=position.qty,
            entry=position.entry,
            exit=position.current_price,
            pnl=position.pnl,
            r_multiple=r_multiple,
            agent=agent,
            opened_at=position.opened_at,
            closed_at=datetime.now()
        )
        
        self.trades.append(trade)
        self.trade_id_counter += 1
        
        # Save to database if available
        if self.db:
            try:
                self.db.save_trade(trade)
                print(f"💾 Trade saved to database: {symbol} - P&L: ${trade.pnl:.2f}")
            except Exception as e:
                print(f"❌ Error saving trade to database: {e}")
        
        return trade
    
    def get_positions(self) -> list[Position]:
        """Get all open positions."""
        return list(self.positions.values())
    
    def get_trades(self, limit: Optional[int] = None) -> list[Trade]:
        """Get trade history."""
        trades = sorted(self.trades, key=lambda t: t.closed_at, reverse=True)
        return trades[:limit] if limit else trades
    
    def get_equity(self) -> float:
        """Get current equity (including unrealized P&L)."""
        unrealized_pnl = sum(p.pnl for p in self.positions.values())
        return self.equity + unrealized_pnl
    
    def reset(self):
        """Reset simulator to initial state."""
        self.equity = self.initial_equity
        self.positions.clear()
        self.trades.clear()
        self.bars_held.clear()
        self.position_id_counter = 1
        self.trade_id_counter = 1


# Global simulator instance
from db.models import db as database
simulator = PaperTradingSimulator(db=database)
