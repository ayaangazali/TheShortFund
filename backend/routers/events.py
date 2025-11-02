"""Events router for earnings calendar."""
from fastapi import APIRouter, Query
from datetime import date, datetime, timedelta
from data import provider
from agents.eventedge import EventEdgeAgent
from utils.schema import APIResponse, EarningsEvent
from db.models import db

router = APIRouter(prefix="/events", tags=["events"])

eventedge = EventEdgeAgent()


@router.get("/earnings")
async def get_earnings_calendar(
    from_date: str = Query(None, description="Start date (YYYY-MM-DD)"),
    to_date: str = Query(None, description="End date (YYYY-MM-DD)"),
    symbol: str = Query(None, description="Optional symbol filter")
):
    """Get earnings calendar."""
    try:
        # Parse dates or use defaults
        if from_date:
            start = datetime.fromisoformat(from_date).date()
        else:
            start = date.today()
        
        if to_date:
            end = datetime.fromisoformat(to_date).date()
        else:
            end = start + timedelta(days=30)
        
        # Get earnings events
        if symbol:
            events = provider.get_earnings(symbol, start, end)
        else:
            # Get for popular symbols
            symbols = ["AAPL", "MSFT", "GOOGL", "TSLA", "NVDA", "META", "AMZN"]
            events = []
            for sym in symbols:
                try:
                    sym_events = provider.get_earnings(sym, start, end)
                    events.extend(sym_events)
                except:
                    continue
            
            # Sort by date
            events.sort(key=lambda x: x['date'], reverse=True)
        
        # Save to database
        for event in events:
            try:
                db.save_earnings_event(
                    symbol=event['symbol'],
                    event_date=event['date'],
                    estimate=event.get('estimate'),
                    actual=event.get('actual'),
                    surprise_pct=event.get('surprise_pct')
                )
            except:
                pass
        
        return APIResponse(status="ok", data={"events": events})
    
    except Exception as e:
        return APIResponse(status="error", error=str(e))


@router.post("/earnings/check")
async def check_earnings_event(
    symbol: str = Query(...),
    event_date: str = Query(...)
):
    """Check what to do around an earnings event."""
    try:
        # Parse event date
        er_date = datetime.fromisoformat(event_date).date()
        
        # Get OHLC data
        ohlc = provider.get_ohlc(symbol, "1d", 50)
        
        # Get event check
        check = eventedge.check_event(symbol, ohlc, er_date)
        
        return APIResponse(status="ok", data=check.dict())
    
    except Exception as e:
        return APIResponse(status="error", error=str(e))
