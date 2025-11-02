"""Database models and helpers."""
import sqlite3
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict
import json
from utils.config import config
from utils.schema import Trade, Position, Signal


class Database:
    """SQLite database manager."""
    
    def __init__(self, db_path: Optional[str] = None):
        """Initialize database."""
        self.db_path = db_path or config.DATABASE_PATH
        self._ensure_db_exists()
    
    def _ensure_db_exists(self):
        """Ensure database file and schema exist."""
        db_file = Path(self.db_path)
        db_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Create schema if needed
        if not db_file.exists():
            self._init_schema()
    
    def _init_schema(self):
        """Initialize database schema."""
        schema_path = Path(__file__).parent / "sqlite_init.sql"
        
        with open(schema_path, 'r') as f:
            schema_sql = f.read()
        
        conn = self.get_connection()
        try:
            conn.executescript(schema_sql)
            conn.commit()
        finally:
            conn.close()
    
    def get_connection(self) -> sqlite3.Connection:
        """Get database connection."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    # Trade methods
    def save_trade(self, trade: Trade) -> int:
        """Save a closed trade."""
        conn = self.get_connection()
        try:
            cursor = conn.execute(
                """
                INSERT INTO trades (
                    symbol, side, qty, entry_price, exit_price,
                    pnl, r_multiple, agent, opened_at, closed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    trade.symbol, trade.side, trade.qty, trade.entry,
                    trade.exit, trade.pnl, trade.r_multiple, trade.agent,
                    trade.opened_at, trade.closed_at
                )
            )
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()
    
    def get_trades(self, limit: Optional[int] = None, symbol: Optional[str] = None) -> List[Trade]:
        """Get trade history."""
        conn = self.get_connection()
        try:
            query = "SELECT * FROM trades"
            params = []
            
            if symbol:
                query += " WHERE symbol = ?"
                params.append(symbol)
            
            query += " ORDER BY closed_at DESC"
            
            if limit:
                query += " LIMIT ?"
                params.append(limit)
            
            cursor = conn.execute(query, params)
            rows = cursor.fetchall()
            
            return [
                Trade(
                    id=row['id'],
                    symbol=row['symbol'],
                    side=row['side'],
                    qty=row['qty'],
                    entry=row['entry_price'],
                    exit=row['exit_price'],
                    pnl=row['pnl'],
                    r_multiple=row['r_multiple'],
                    agent=row['agent'],
                    opened_at=datetime.fromisoformat(row['opened_at']),
                    closed_at=datetime.fromisoformat(row['closed_at'])
                )
                for row in rows
            ]
        finally:
            conn.close()
    
    # Position methods
    def save_position(self, position: Position):
        """Save or update a position."""
        conn = self.get_connection()
        try:
            conn.execute(
                """
                INSERT OR REPLACE INTO positions (
                    symbol, side, qty, entry_price, current_price,
                    stop_loss, take_profit, pnl, pnl_pct, bars_held,
                    agent, opened_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    position.symbol, position.side, position.qty,
                    position.entry, position.current_price,
                    position.stop_loss, position.take_profit,
                    position.pnl, position.pnl_pct, position.bars_held,
                    'agent', position.opened_at, datetime.now()
                )
            )
            conn.commit()
        finally:
            conn.close()
    
    def delete_position(self, symbol: str):
        """Delete a position."""
        conn = self.get_connection()
        try:
            conn.execute("DELETE FROM positions WHERE symbol = ?", (symbol,))
            conn.commit()
        finally:
            conn.close()
    
    def get_positions(self) -> List[Position]:
        """Get all active positions."""
        conn = self.get_connection()
        try:
            cursor = conn.execute("SELECT * FROM positions")
            rows = cursor.fetchall()
            
            return [
                Position(
                    id=row['id'],
                    symbol=row['symbol'],
                    side=row['side'],
                    qty=row['qty'],
                    entry=row['entry_price'],
                    current_price=row['current_price'],
                    stop_loss=row['stop_loss'],
                    take_profit=row['take_profit'],
                    pnl=row['pnl'],
                    pnl_pct=row['pnl_pct'],
                    bars_held=row['bars_held'],
                    opened_at=datetime.fromisoformat(row['opened_at'])
                )
                for row in rows
            ]
        finally:
            conn.close()
    
    # Signal methods
    def save_signal(self, signal: Signal):
        """Save a generated signal."""
        conn = self.get_connection()
        try:
            context_json = json.dumps(signal.context.dict()) if signal.context else None
            
            conn.execute(
                """
                INSERT INTO signals (
                    agent, symbol, side, entry_price, stop_loss,
                    take_profit, confidence, explanation, context_data
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    signal.agent, signal.symbol, signal.side,
                    signal.entry, signal.stop_loss, signal.take_profit,
                    signal.confidence, signal.explain, context_json
                )
            )
            conn.commit()
        finally:
            conn.close()
    
    # Equity curve methods
    def save_equity_snapshot(self, equity: float, pnl_change: float = 0):
        """Save equity curve snapshot."""
        conn = self.get_connection()
        try:
            conn.execute(
                "INSERT INTO equity_curve (timestamp, equity, pnl_change) VALUES (?, ?, ?)",
                (datetime.now(), equity, pnl_change)
            )
            conn.commit()
        finally:
            conn.close()
    
    def get_equity_curve(self, days: int = 30) -> List[Dict]:
        """Get equity curve data."""
        conn = self.get_connection()
        try:
            cursor = conn.execute(
                """
                SELECT timestamp, equity, pnl_change
                FROM equity_curve
                WHERE timestamp >= datetime('now', '-' || ? || ' days')
                ORDER BY timestamp
                """,
                (days,)
            )
            rows = cursor.fetchall()
            
            return [
                {
                    'timestamp': row['timestamp'],
                    'equity': row['equity'],
                    'pnl_change': row['pnl_change']
                }
                for row in rows
            ]
        finally:
            conn.close()
    
    # Earnings methods
    def save_earnings_event(self, symbol: str, event_date: str, 
                           estimate: Optional[float] = None,
                           actual: Optional[float] = None,
                           surprise_pct: Optional[float] = None):
        """Save earnings event."""
        conn = self.get_connection()
        try:
            conn.execute(
                """
                INSERT OR REPLACE INTO earnings_events
                (symbol, event_date, estimate, actual, surprise_pct)
                VALUES (?, ?, ?, ?, ?)
                """,
                (symbol, event_date, estimate, actual, surprise_pct)
            )
            conn.commit()
        finally:
            conn.close()
    
    def get_earnings_events(self, symbol: Optional[str] = None,
                           start_date: Optional[str] = None,
                           end_date: Optional[str] = None) -> List[Dict]:
        """Get earnings events."""
        conn = self.get_connection()
        try:
            query = "SELECT * FROM earnings_events WHERE 1=1"
            params = []
            
            if symbol:
                query += " AND symbol = ?"
                params.append(symbol)
            
            if start_date:
                query += " AND event_date >= ?"
                params.append(start_date)
            
            if end_date:
                query += " AND event_date <= ?"
                params.append(end_date)
            
            query += " ORDER BY event_date DESC"
            
            cursor = conn.execute(query, params)
            rows = cursor.fetchall()
            
            return [dict(row) for row in rows]
        finally:
            conn.close()


# Global database instance
db = Database()
