"""Backtest router."""
from fastapi import APIRouter, Body
from datetime import datetime
from data import provider
from agents.pulsetrade import PulseTradeAgent
from agents.swingsage import SwingSageAgent
from trading.backtest import Backtester
from utils.schema import APIResponse, BacktestRequest
import pandas as pd

router = APIRouter(prefix="/backtest", tags=["backtest"])

# Initialize agents and backtester
pulsetrade = PulseTradeAgent()
swingsage = SwingSageAgent()
backtester = Backtester()


@router.post("/pulsetrade")
async def backtest_pulsetrade(request: BacktestRequest = Body(...)):
    """Run backtest for PulseTrade agent."""
    try:
        # Get historical data
        # Calculate number of bars needed
        days_diff = (request.to_date - request.from_date).days
        lookback = days_diff * 390 if request.timeframe == "1m" else days_diff
        
        ohlc = provider.get_ohlc(request.symbol, request.timeframe, lookback)
        
        # Filter by date range
        ohlc = ohlc[
            (ohlc.index >= pd.Timestamp(request.from_date)) &
            (ohlc.index <= pd.Timestamp(request.to_date))
        ]
        
        # Define signal function
        def signal_func(df):
            signals = pd.Series(0, index=df.index)
            
            # This is simplified - in reality would iterate and call agent
            # For now, return sample signals
            return signals
        
        # Run backtest
        result = backtester.run(
            ohlc=ohlc,
            signal_func=signal_func,
            stop_loss_atr=1.0,
            take_profit_atr=1.5,
            time_stop=8
        )
        
        return APIResponse(status="ok", data=result.dict())
    
    except Exception as e:
        return APIResponse(status="error", error=str(e))


@router.post("/swingsage")
async def backtest_swingsage(request: BacktestRequest = Body(...)):
    """Run backtest for SwingSage agent."""
    try:
        # Get historical data
        days_diff = (request.to_date - request.from_date).days
        ohlc = provider.get_ohlc(request.symbol, request.timeframe, days_diff)
        
        # Filter by date range
        ohlc = ohlc[
            (ohlc.index >= pd.Timestamp(request.from_date)) &
            (ohlc.index <= pd.Timestamp(request.to_date))
        ]
        
        # Define signal function
        def signal_func(df):
            signals = pd.Series(0, index=df.index)
            return signals
        
        # Run backtest
        result = backtester.run(
            ohlc=ohlc,
            signal_func=signal_func,
            stop_loss_atr=2.0,
            take_profit_atr=3.0,
            time_stop=20
        )
        
        return APIResponse(status="ok", data=result.dict())
    
    except Exception as e:
        return APIResponse(status="error", error=str(e))
