"""FastAPI main application."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from utils.config import config
from routers import market, signals, orders, events, backtest, swarms

# Initialize database
from utils.config import Config
Config.ensure_db_directory()

from db.models import db

# Create FastAPI app
app = FastAPI(
    title="Swarms Finance Agents API",
    description="Real-time trading signals from AI agents powered by Swarms",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(market.router)
app.include_router(signals.router)
app.include_router(orders.router)
app.include_router(events.router)
app.include_router(backtest.router)
app.include_router(swarms.router)


@app.get("/")
async def root():
    """API root endpoint."""
    return {
        "name": "Swarms Finance Agents API",
        "version": "1.0.0",
        "status": "operational",
        "agents": ["PulseTrade", "SwingSage", "EventEdge", "WhyBuy"],
        "swarms_enabled": True,
        "features": ["Real-time Market Data", "AI Trading Signals", "Paper Trading", "Swarms AI Analysis"],
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "provider": config.PROVIDER,
        "paper_trading": config.PAPER_TRADING
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app:app",
        host=config.BACKEND_HOST,
        port=config.BACKEND_PORT,
        reload=True
    )
