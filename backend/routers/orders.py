"""Orders and trading router."""
from fastapi import APIRouter, Body
from typing import Optional
from trading.sim import simulator
from trading.risk import risk_manager
from trading.portfolio import Portfolio
from data import provider
from utils.schema import APIResponse, OrderRequest
from db.models import db

router = APIRouter(prefix="/orders", tags=["orders"])

# Initialize portfolio
portfolio = Portfolio(simulator)


@router.post("/paper")
async def execute_paper_order(order: OrderRequest = Body(...)):
    """Execute a paper trading order."""
    try:
        # Check if trading is allowed
        if not risk_manager.is_trading_allowed():
            return APIResponse(
                status="error",
                error="Daily loss limit reached. Trading halted."
            )
        
        # Check risk rules
        allowed, reason = risk_manager.check_trade_allowed(
            order.symbol,
            simulator.positions,
            simulator.get_equity()
        )
        
        if not allowed:
            return APIResponse(status="error", error=reason)
        
        # Get current price if not provided
        if not order.entry:
            # Get latest price from provider
            ohlc = provider.get_ohlc(order.symbol, "1m", 1)
            current_price = ohlc['close'].iloc[-1]
        else:
            current_price = order.entry
        
        # Calculate position size if not provided
        if not order.qty and order.stop_loss:
            order.qty = risk_manager.calculate_position_size(
                simulator.get_equity(),
                order.entry,
                order.stop_loss
            )
        
        # Execute order
        result = simulator.execute_order(order, current_price)
        
        if result["status"] == "ok":
            # Save position to database
            if "position" in result:
                db.save_position(result["position"])
        
        return APIResponse(
            status=result["status"],
            data=result.get("position"),
            error=result.get("message") if result["status"] == "error" else None
        )
    
    except Exception as e:
        return APIResponse(status="error", error=str(e))


@router.get("/positions")
async def get_positions():
    """Get all open positions."""
    try:
        positions = simulator.get_positions()
        return APIResponse(
            status="ok",
            data={"positions": [p.dict() for p in positions]}
        )
    
    except Exception as e:
        return APIResponse(status="error", error=str(e))


@router.delete("/positions/{symbol}")
async def close_position(symbol: str):
    """Close a specific position."""
    try:
        trade = simulator.close_position(symbol, "manual", "user_request")
        
        if trade:
            # Save trade to database
            db.save_trade(trade)
            db.delete_position(symbol)
            
            # Record R-multiple
            risk_manager.record_trade(trade.r_multiple)
            
            return APIResponse(
                status="ok",
                data={"trade": trade.dict()}
            )
        else:
            return APIResponse(
                status="error",
                error=f"No position found for {symbol}"
            )
    
    except Exception as e:
        return APIResponse(status="error", error=str(e))


@router.get("/pnl/today")
async def get_pnl_today():
    """Get today's P&L summary."""
    try:
        pnl_summary = portfolio.get_pnl_summary()
        return APIResponse(status="ok", data=pnl_summary.dict())
    
    except Exception as e:
        return APIResponse(status="error", error=str(e))


@router.get("/pnl/summary")
async def get_pnl_summary():
    """Get comprehensive portfolio summary."""
    try:
        summary = portfolio.get_summary()
        return APIResponse(status="ok", data=summary)
    
    except Exception as e:
        return APIResponse(status="error", error=str(e))


@router.get("/equity/curve")
async def get_equity_curve(days: int = 30):
    """Get equity curve."""
    try:
        curve = portfolio.get_equity_curve(days)
        return APIResponse(status="ok", data={"curve": curve})
    
    except Exception as e:
        return APIResponse(status="error", error=str(e))


@router.get("/trades")
async def get_trades(limit: Optional[int] = 50):
    """Get trade history."""
    try:
        trades = simulator.get_trades(limit)
        return APIResponse(
            status="ok",
            data={"trades": [t.dict() for t in trades]}
        )
    
    except Exception as e:
        return APIResponse(status="error", error=str(e))


@router.post("/kill-switch")
async def activate_kill_switch():
    """Emergency kill switch - close all positions."""
    try:
        closed_trades = []
        positions = simulator.get_positions()
        
        for position in positions:
            trade = simulator.close_position(position.symbol, "manual", "kill_switch")
            if trade:
                db.save_trade(trade)
                db.delete_position(position.symbol)
                risk_manager.record_trade(trade.r_multiple)
                closed_trades.append(trade.dict())
        
        return APIResponse(
            status="ok",
            data={
                "message": f"Closed {len(closed_trades)} positions",
                "trades": closed_trades
            }
        )
    
    except Exception as e:
        return APIResponse(status="error", error=str(e))
