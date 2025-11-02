"""Portfolio management and tracking."""
from datetime import datetime, timedelta
from typing import Optional
from utils.schema import Position, Trade, PnLSummary


class Portfolio:
    """Portfolio tracker for positions and P&L."""
    
    def __init__(self, simulator):
        """Initialize portfolio with a simulator instance."""
        self.simulator = simulator
    
    def get_summary(self) -> dict:
        """Get portfolio summary."""
        positions = self.simulator.get_positions()
        trades = self.simulator.get_trades()
        
        # Calculate unrealized P&L
        unrealized_pnl = sum(p.pnl for p in positions)
        
        # Calculate realized P&L
        realized_pnl = sum(t.pnl for t in trades)
        
        # Total equity
        total_equity = self.simulator.get_equity()
        
        return {
            'equity': total_equity,
            'cash': self.simulator.equity,
            'unrealized_pnl': unrealized_pnl,
            'realized_pnl': realized_pnl,
            'total_pnl': unrealized_pnl + realized_pnl,
            'positions_count': len(positions),
            'trades_count': len(trades)
        }
    
    def get_pnl_summary(self) -> PnLSummary:
        """Get P&L summary for different timeframes."""
        trades = self.simulator.get_trades()
        positions = self.simulator.get_positions()
        now = datetime.now()
        
        # Get unrealized P&L from open positions
        unrealized_pnl = sum(p.pnl for p in positions)
        
        # Today's trades (closed)
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        today_trades = [t for t in trades if t.closed_at >= today_start]
        today_realized_pnl = sum(t.pnl for t in today_trades)
        
        # Today's positions (opened today - unrealized)
        today_positions = [p for p in positions if p.opened_at >= today_start]
        today_unrealized_pnl = sum(p.pnl for p in today_positions)
        
        # Total today P&L (realized + unrealized)
        today_pnl = today_realized_pnl + today_unrealized_pnl
        
        # This week's trades (closed)
        week_start = now - timedelta(days=now.weekday())
        week_trades = [t for t in trades if t.closed_at >= week_start]
        week_realized_pnl = sum(t.pnl for t in week_trades)
        
        # This week's positions (opened this week - unrealized)
        week_positions = [p for p in positions if p.opened_at >= week_start]
        week_unrealized_pnl = sum(p.pnl for p in week_positions)
        
        # Total week P&L (realized + unrealized)
        week_pnl = week_realized_pnl + week_unrealized_pnl
        
        # Calculate win rate (only closed trades)
        if trades:
            winning_trades = [t for t in trades if t.pnl > 0]
            win_rate = (len(winning_trades) / len(trades)) * 100
        else:
            win_rate = 0.0
        
        # Calculate average R-multiple (only closed trades)
        if trades:
            avg_r = sum(t.r_multiple for t in trades) / len(trades)
        else:
            avg_r = 0.0
        
        # Daily R (only closed trades)
        if today_trades:
            daily_r = sum(t.r_multiple for t in today_trades)
        else:
            daily_r = 0.0
        
        return PnLSummary(
            today=today_pnl,
            week=week_pnl,
            total_trades=len(trades),
            win_rate=win_rate,
            avg_r=avg_r,
            daily_r=daily_r
        )
    
    def get_equity_curve(self, days: int = 30) -> list[dict]:
        """Get equity curve for last N days."""
        trades = self.simulator.get_trades()
        
        # Sort trades by date
        sorted_trades = sorted(trades, key=lambda t: t.closed_at)
        
        curve = []
        running_equity = self.simulator.initial_equity
        
        for trade in sorted_trades:
            running_equity += trade.pnl
            curve.append({
                'timestamp': trade.closed_at.isoformat(),
                'equity': running_equity,
                'pnl': trade.pnl
            })
        
        # Add current equity
        curve.append({
            'timestamp': datetime.now().isoformat(),
            'equity': self.simulator.get_equity(),
            'pnl': 0
        })
        
        return curve[-days:] if len(curve) > days else curve
    
    def get_position_allocation(self) -> dict[str, float]:
        """Get position allocation as percentage of equity."""
        positions = self.simulator.get_positions()
        total_equity = self.simulator.get_equity()
        
        allocation = {}
        for position in positions:
            position_value = position.qty * position.current_price
            allocation[position.symbol] = (position_value / total_equity) * 100
        
        return allocation
    
    def get_performance_metrics(self) -> dict:
        """Calculate comprehensive performance metrics."""
        trades = self.simulator.get_trades()
        
        if not trades:
            return {
                'total_trades': 0,
                'win_rate': 0.0,
                'avg_win': 0.0,
                'avg_loss': 0.0,
                'profit_factor': 0.0,
                'expectancy': 0.0,
                'sharpe_ratio': 0.0
            }
        
        winning_trades = [t for t in trades if t.pnl > 0]
        losing_trades = [t for t in trades if t.pnl < 0]
        
        win_rate = (len(winning_trades) / len(trades)) * 100
        avg_win = sum(t.pnl for t in winning_trades) / len(winning_trades) if winning_trades else 0
        avg_loss = sum(t.pnl for t in losing_trades) / len(losing_trades) if losing_trades else 0
        
        total_wins = sum(t.pnl for t in winning_trades)
        total_losses = abs(sum(t.pnl for t in losing_trades))
        
        profit_factor = total_wins / total_losses if total_losses > 0 else 0
        expectancy = (win_rate / 100 * avg_win) + ((1 - win_rate / 100) * avg_loss)
        
        # Simple Sharpe ratio (assuming risk-free rate = 0)
        returns = [t.pnl for t in trades]
        avg_return = sum(returns) / len(returns)
        std_return = (sum((r - avg_return) ** 2 for r in returns) / len(returns)) ** 0.5
        sharpe_ratio = avg_return / std_return if std_return > 0 else 0
        
        return {
            'total_trades': len(trades),
            'win_rate': win_rate,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'profit_factor': profit_factor,
            'expectancy': expectancy,
            'sharpe_ratio': sharpe_ratio
        }
