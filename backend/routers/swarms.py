"""
API Router for Swarms AI integration endpoints.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional
from utils.swarms_integration import get_swarms_analyzer

router = APIRouter(prefix="/swarms", tags=["Swarms AI"])


class MarketAnalysisRequest(BaseModel):
    """Request for market analysis."""
    symbol: str
    price_data: Dict[str, float]
    indicators: Dict[str, float]


class SignalValidationRequest(BaseModel):
    """Request for signal validation."""
    symbol: str
    side: str
    entry: float
    stop_loss: float
    take_profit: float
    risk_reward: float
    setup_description: Optional[str] = ""


class RiskAssessmentRequest(BaseModel):
    """Request for risk assessment."""
    symbol: str
    shares: int
    entry: float
    current_price: float
    unrealized_pnl: float
    portfolio_equity: float
    num_positions: int
    daily_pnl: float


@router.get("/status")
async def get_swarms_status():
    """
    Get Swarms integration status.
    
    Returns:
        Status information about Swarms integration
    """
    analyzer = get_swarms_analyzer()
    return {
        "enabled": analyzer.enabled,
        "api_key_set": analyzer.api_key is not None,
        "agents_ready": analyzer.enabled
    }


@router.post("/analyze/market")
async def analyze_market(request: MarketAnalysisRequest):
    """
    Get AI-powered market analysis for a symbol.
    
    Args:
        request: Market analysis request with symbol and data
        
    Returns:
        Market analysis from Swarms AI
    """
    analyzer = get_swarms_analyzer()
    
    if not analyzer.enabled:
        raise HTTPException(
            status_code=503,
            detail="Swarms integration not available. Set SWARMS_API_KEY environment variable."
        )
    
    try:
        analysis = await analyzer.analyze_market_context(
            symbol=request.symbol,
            price_data=request.price_data,
            indicators=request.indicators
        )
        
        return {
            "symbol": request.symbol,
            "analysis": analysis,
            "timestamp": "now"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/validate/signal")
async def validate_signal(request: SignalValidationRequest):
    """
    Validate a trading signal using Swarms AI.
    
    Args:
        request: Signal validation request
        
    Returns:
        Validation score and reasoning
    """
    analyzer = get_swarms_analyzer()
    
    if not analyzer.enabled:
        # Return default validation if Swarms unavailable
        return {
            "score": 75,
            "reasoning": "Swarms validation unavailable - using default scoring",
            "enabled": False
        }
    
    try:
        signal_data = {
            "symbol": request.symbol,
            "side": request.side,
            "entry": request.entry,
            "stop_loss": request.stop_loss,
            "take_profit": request.take_profit,
            "risk_reward": request.risk_reward,
            "setup_description": request.setup_description or "No description"
        }
        
        result = await analyzer.validate_signal(signal_data)
        result["enabled"] = True
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/assess/risk")
async def assess_risk(request: RiskAssessmentRequest):
    """
    Get AI-powered risk assessment for a position.
    
    Args:
        request: Risk assessment request
        
    Returns:
        Risk assessment from Swarms AI
    """
    analyzer = get_swarms_analyzer()
    
    if not analyzer.enabled:
        raise HTTPException(
            status_code=503,
            detail="Swarms integration not available"
        )
    
    try:
        position_data = {
            "symbol": request.symbol,
            "shares": request.shares,
            "entry": request.entry,
            "current_price": request.current_price,
            "unrealized_pnl": request.unrealized_pnl
        }
        
        portfolio_data = {
            "equity": request.portfolio_equity,
            "num_positions": request.num_positions,
            "daily_pnl": request.daily_pnl
        }
        
        assessment = await analyzer.assess_risk(position_data, portfolio_data)
        
        return {
            "symbol": request.symbol,
            "assessment": assessment,
            "timestamp": "now"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
