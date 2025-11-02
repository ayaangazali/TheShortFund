"""Market data router."""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from typing import Optional
import asyncio
from data import provider
from utils.schema import APIResponse
from trading.sim import simulator

router = APIRouter(prefix="/market", tags=["market"])


@router.get("/ohlc")
async def get_ohlc(
    symbol: str = Query(..., description="Stock symbol"),
    tf: str = Query("1m", description="Timeframe"),
    lookback: int = Query(400, description="Number of bars")
):
    """Get historical OHLC data."""
    try:
        df = provider.get_ohlc(symbol, tf, lookback)
        
        # Convert to list of dicts
        data = df.reset_index().to_dict('records')
        
        # Convert timestamps to ISO format
        for bar in data:
            if 'timestamp' in bar:
                bar['timestamp'] = bar['timestamp'].isoformat()
        
        return APIResponse(status="ok", data={"bars": data})
    
    except Exception as e:
        return APIResponse(status="error", error=str(e))


@router.websocket("/stream")
async def stream_market_data(websocket: WebSocket, symbol: str = "AAPL"):
    """WebSocket endpoint for real-time market data."""
    await websocket.accept()
    
    try:
        async for bar in provider.subscribe(symbol, "1m", None):
            # Update position prices in real-time
            if 'close' in bar:
                simulator.update_positions({symbol: bar['close']})
                
                # Check for automatic exits (stop-loss, take-profit, time-stop)
                closed_trades = simulator.check_exits(
                    time_stop=None,  # Set to number of bars if you want time-based stops
                    agent="auto_exit"
                )
                
                # Log closed trades
                for trade in closed_trades:
                    print(f"🔴 AUTO-CLOSED: {trade.symbol} {trade.side.upper()} - "
                          f"Entry: ${trade.entry:.2f}, Exit: ${trade.exit:.2f}, "
                          f"P&L: ${trade.pnl:.2f} ({trade.r_multiple:.2f}R)")
            
            await websocket.send_json(bar)
            
    except WebSocketDisconnect:
        print(f"WebSocket disconnected for {symbol}")
    except Exception as e:
        print(f"WebSocket error: {e}")
        await websocket.close()
