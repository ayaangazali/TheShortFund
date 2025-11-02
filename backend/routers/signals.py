"""Signals router."""
from fastapi import APIRouter, Query, Body
from typing import Optional
from data import provider
from agents.pulsetrade import PulseTradeAgent
from agents.swingsage import SwingSageAgent
from agents.eventedge import EventEdgeAgent
from agents.explain import WhyBuyAgent
from utils.schema import APIResponse, SignalRequest, ScanRequest, ScanResult
from db.models import db

router = APIRouter(prefix="/signals", tags=["signals"])

# Initialize agents
pulsetrade = PulseTradeAgent()
swingsage = SwingSageAgent()
eventedge = EventEdgeAgent()
whybuy = WhyBuyAgent()


@router.post("/pulsetrade")
async def generate_pulsetrade_signal(
    symbol: str = Query(...),
    tf: str = Query("1m")
):
    """Generate PulseTrade signal."""
    try:
        # Get OHLC data
        ohlc = provider.get_ohlc(symbol, tf, 400)
        
        # Generate signal
        signal = pulsetrade.generate_signal(symbol, ohlc, tf)
        
        # Enhance with explanation
        signal = whybuy.enhance_signal(signal, ohlc)
        
        # Save signal to database
        db.save_signal(signal)
        
        return APIResponse(status="ok", data=signal.dict())
    
    except Exception as e:
        return APIResponse(status="error", error=str(e))


@router.post("/swingsage")
async def generate_swingsage_signal(
    symbol: str = Query(...),
    tf: str = Query("1d")
):
    """Generate SwingSage signal."""
    try:
        # Get OHLC data
        ohlc = provider.get_ohlc(symbol, tf, 100)
        
        # Get earnings events
        from datetime import date, timedelta
        start = date.today()
        end = start + timedelta(days=30)
        earnings = provider.get_earnings(symbol, start, end)
        earnings_dates = [e['date'] for e in earnings]
        
        # Generate signal
        signal = swingsage.generate_signal(symbol, ohlc, tf, earnings_dates)
        
        # Enhance with explanation
        signal = whybuy.enhance_signal(signal, ohlc)
        
        # Save signal
        db.save_signal(signal)
        
        return APIResponse(status="ok", data=signal.dict())
    
    except Exception as e:
        return APIResponse(status="error", error=str(e))


@router.post("/swingsage/scan")
async def scan_swingsage(request: ScanRequest = Body(...)):
    """Scan multiple symbols with SwingSage."""
    try:
        results = []
        
        for symbol in request.universe:
            try:
                # Get data
                ohlc = provider.get_ohlc(symbol, "1d", 100)
                
                # Generate signal
                signal = swingsage.generate_signal(symbol, ohlc, "1d")
                signal = whybuy.enhance_signal(signal, ohlc)
                
                # Generate sparkline (last 20 closes)
                sparkline = ohlc['close'].tail(20).tolist()
                
                scan_result = ScanResult(
                    symbol=symbol,
                    signal=signal,
                    sparkline=sparkline
                )
                
                results.append(scan_result.dict())
                
            except Exception as e:
                print(f"Error scanning {symbol}: {e}")
                continue
        
        return APIResponse(status="ok", data={"results": results})
    
    except Exception as e:
        return APIResponse(status="error", error=str(e))


@router.post("/eventedge")
async def generate_eventedge_signal(
    symbol: str = Query(...)
):
    """Generate EventEdge signal."""
    try:
        # Get OHLC data
        ohlc = provider.get_ohlc(symbol, "1d", 50)
        
        # Get next earnings event
        from datetime import date, timedelta
        start = date.today()
        end = start + timedelta(days=90)
        earnings = provider.get_earnings(symbol, start, end)
        
        if not earnings:
            return APIResponse(
                status="ok", 
                data={
                    "agent": "EventEdge",
                    "symbol": symbol,
                    "side": "none",
                    "explain": "No upcoming earnings events"
                }
            )
        
        # Use first earnings event
        next_earnings = earnings[0]
        
        # Generate signal
        signal = eventedge.generate_signal(symbol, ohlc, next_earnings, "1d")
        signal = whybuy.enhance_signal(signal, ohlc)
        
        # Save signal
        db.save_signal(signal)
        
        return APIResponse(status="ok", data=signal.dict())
    
    except Exception as e:
        return APIResponse(status="error", error=str(e))
