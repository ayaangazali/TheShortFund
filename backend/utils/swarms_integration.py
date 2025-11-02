"""
Swarms API Integration for AI-powered trading agent enhancements.

This module integrates with the Swarms API to enhance trading agents
with additional AI capabilities for market analysis and decision-making.
Uses Google Gemini as the LLM provider with ConcurrentWorkflow for parallel execution.
"""

import os
from typing import Optional, Dict, Any, List
import asyncio
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

try:
    from swarms import Agent
    SWARMS_AVAILABLE = True
except ImportError:
    SWARMS_AVAILABLE = False
    print("Warning: swarms library not installed. Run: pip install swarms")


class SwarmsAnalyzer:
    """
    Integrates Swarms AI agents for enhanced trading analysis using Google Gemini.
    """
    
    def __init__(self, api_key: Optional[str] = None, gemini_api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("SWARMS_API_KEY")
        self.gemini_api_key = gemini_api_key or os.getenv("GEMINI_API_KEY")
        self.model_name = os.getenv("LLM_MODEL", "gemini-2.0-flash-exp")
        
        # Enable if we have either Swarms key or can use Gemini directly
        self.enabled = SWARMS_AVAILABLE and (self.api_key is not None or self.gemini_api_key is not None)
        
        if self.enabled:
            self._init_agents()
        else:
            if not SWARMS_AVAILABLE:
                print("Swarms integration disabled. Install with: pip install swarms")
            else:
                print("Swarms integration disabled. Set SWARMS_API_KEY or GEMINI_API_KEY to enable.")
    
    def _init_agents(self):
        """Initialize Swarms AI agents for concurrent workflow analysis using Gemini."""
        try:
            # Set Gemini API key if available
            if self.gemini_api_key:
                os.environ["GEMINI_API_KEY"] = self.gemini_api_key
            
            # Market Analysis Agent - Independent parallel task
            self.market_agent = Agent(
                agent_name="MarketAnalyzer",
                system_prompt="""You are an expert market analyst specializing in technical analysis.
                Analyze market conditions, trends, and provide concise insights for trading decisions.
                Focus on: trend direction, key support/resistance levels, momentum, and risk factors.
                Keep responses under 100 words.""",
                model_name=self.model_name,
                max_loops=1,
                verbose=False,
            )
            
            # Risk Assessment Agent - Independent parallel task
            self.risk_agent = Agent(
                agent_name="RiskAssessor",
                system_prompt="""You are a risk management expert for trading systems.
                Assess trade risk, position sizing, and provide risk-adjusted recommendations.
                Focus on: R-multiples, win probability, drawdown risk, and position limits.
                Keep responses under 75 words.""",
                model_name=self.model_name,
                max_loops=1,
                verbose=False,
            )
            
            # Signal Validator Agent - Independent parallel task
            self.validator_agent = Agent(
                agent_name="SignalValidator",
                system_prompt="""You are a trading signal validator.
                Review trading signals for quality, confluence, and execution probability.
                Provide a validation score (0-100) and brief reasoning.
                Keep responses under 50 words.""",
                model_name=self.model_name,
                max_loops=1,
                verbose=False,
            )
            
            # Thread pool for concurrent execution
            self.executor = ThreadPoolExecutor(max_workers=3)
            
            print(f"✅ Swarms ConcurrentWorkflow initialized with {self.model_name}")
            print(f"✅ 3 agents ready for parallel execution: MarketAnalyzer, RiskAssessor, SignalValidator")
            
        except Exception as e:
            print(f"Failed to initialize Swarms agents: {e}")
            self.enabled = False
    
    async def analyze_market_context(
        self, 
        symbol: str, 
        price_data: Dict[str, Any],
        indicators: Dict[str, float]
    ) -> Optional[str]:
        """
        Get AI-powered market context analysis.
        
        Args:
            symbol: Trading symbol
            price_data: Current price and OHLC data
            indicators: Technical indicator values
            
        Returns:
            Analysis text or None if disabled
        """
        if not self.enabled:
            return None
        
        try:
            prompt = f"""Analyze {symbol} market context:
            
Price: ${price_data.get('close', 0):.2f}
Trend: EMA9={indicators.get('ema9', 0):.2f}, EMA21={indicators.get('ema21', 0):.2f}
Momentum: RSI={indicators.get('rsi', 50):.1f}, MACD={indicators.get('macd', 0):.3f}
Volume: VWAP=${indicators.get('vwap', 0):.2f}

Provide brief market outlook and key levels."""

            # Run in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            analysis = await loop.run_in_executor(
                None, 
                self.market_agent.run,
                prompt
            )
            
            return analysis
            
        except Exception as e:
            print(f"Market analysis error: {e}")
            return None


    async def concurrent_trade_analysis(
        self,
        symbol: str,
        price_data: Dict[str, Any],
        indicators: Dict[str, float],
        signal_data: Optional[Dict[str, Any]] = None,
        portfolio_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Run all 3 agents concurrently for comprehensive trade analysis.
        This implements the ConcurrentWorkflow pattern for parallel execution.
        
        Args:
            symbol: Trading symbol
            price_data: Current price and OHLC data
            indicators: Technical indicator values
            signal_data: Optional signal to validate
            portfolio_data: Optional portfolio metrics for risk assessment
            
        Returns:
            Dictionary with results from all 3 agents:
            {
                "market_analysis": str,
                "signal_validation": dict,
                "risk_assessment": str,
                "execution_time": float,
                "agents_used": int
            }
        """
        if not self.enabled:
            return {
                "market_analysis": "Swarms integration disabled",
                "signal_validation": {"score": 75, "reasoning": "Default score"},
                "risk_assessment": "Risk assessment unavailable",
                "execution_time": 0,
                "agents_used": 0
            }
        
        start_time = asyncio.get_event_loop().time()
        
        # Prepare tasks for concurrent execution
        tasks = []
        
        # Task 1: Market Analysis (always run)
        market_prompt = f"""Analyze {symbol} market context:
        
Price: ${price_data.get('close', 0):.2f}
Trend: EMA9={indicators.get('ema9', 0):.2f}, EMA21={indicators.get('ema21', 0):.2f}
Momentum: RSI={indicators.get('rsi', 50):.1f}, MACD={indicators.get('macd', 0):.3f}
Volume: VWAP=${indicators.get('vwap', 0):.2f}

Provide brief market outlook and key levels."""
        
        tasks.append(self._run_agent_async(self.market_agent, market_prompt))
        
        # Task 2: Signal Validation (if signal provided)
        if signal_data:
            signal_prompt = f"""Validate this {signal_data.get('side', 'LONG').upper()} signal for {symbol}:

Entry: ${signal_data.get('entry', 0):.2f}
Stop Loss: ${signal_data.get('stop_loss', 0):.2f}
Target: ${signal_data.get('take_profit', 0):.2f}
Risk/Reward: {signal_data.get('risk_reward', 0):.1f}R

Technical Setup:
{signal_data.get('setup_description', 'Momentum-based signal')}

Provide validation score (0-100) and brief reasoning."""
            
            tasks.append(self._run_agent_async(self.validator_agent, signal_prompt))
        else:
            tasks.append(asyncio.sleep(0))  # Placeholder
        
        # Task 3: Risk Assessment (if portfolio data provided)
        if portfolio_data and signal_data:
            risk_prompt = f"""Assess risk for potential {symbol} position:

Position Size: {signal_data.get('shares', 100)} shares
Entry: ${signal_data.get('entry', 0):.2f}
Stop Loss: ${signal_data.get('stop_loss', 0):.2f}
Risk Amount: ${signal_data.get('risk_amount', 0):.2f}

Portfolio Context:
Equity: ${portfolio_data.get('equity', 100000):.2f}
Open Positions: {portfolio_data.get('num_positions', 0)}
Daily P&L: ${portfolio_data.get('daily_pnl', 0):.2f}

Provide risk assessment and position sizing recommendation."""
            
            tasks.append(self._run_agent_async(self.risk_agent, risk_prompt))
        else:
            tasks.append(asyncio.sleep(0))  # Placeholder
        
        # Execute all tasks concurrently
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Process results
        market_analysis = results[0] if not isinstance(results[0], Exception) else "Market analysis unavailable"
        
        signal_validation = {"score": 75, "reasoning": "No validation performed"}
        if signal_data and len(results) > 1 and not isinstance(results[1], Exception):
            validation_text = results[1]
            # Parse score from response
            score = 75
            try:
                import re
                match = re.search(r'(\d+)(?:/100|%|\s*(?:score|rating))', str(validation_text).lower())
                if match:
                    score = min(100, max(0, int(match.group(1))))
            except:
                pass
            signal_validation = {"score": score, "reasoning": str(validation_text)[:200]}
        
        risk_assessment = "Risk assessment not requested"
        if portfolio_data and len(results) > 2 and not isinstance(results[2], Exception):
            risk_assessment = results[2]
        
        execution_time = asyncio.get_event_loop().time() - start_time
        
        return {
            "market_analysis": str(market_analysis),
            "signal_validation": signal_validation,
            "risk_assessment": str(risk_assessment),
            "execution_time": execution_time,
            "agents_used": 3,
            "swarm_type": "ConcurrentWorkflow"
        }
    
    async def _run_agent_async(self, agent: Any, prompt: str) -> str:
        """Run an agent in the thread pool executor to avoid blocking."""
        loop = asyncio.get_event_loop()
        try:
            result = await loop.run_in_executor(self.executor, agent.run, prompt)
            return result
        except Exception as e:
            return f"Agent error: {str(e)[:100]}"


    async def validate_signal(
        self,
        signal_data: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """
        Validate a trading signal using AI analysis.
        
        Args:
            signal_data: Signal information (side, entry, stop, target, indicators)
            
        Returns:
            Validation result with score and reasoning
        """
        if not self.enabled:
            return {"score": 75, "reasoning": "Swarms validation unavailable"}
        
        try:
            prompt = f"""Validate this {signal_data['side'].upper()} signal for {signal_data['symbol']}:

Entry: ${signal_data['entry']:.2f}
Stop Loss: ${signal_data['stop_loss']:.2f}
Target: ${signal_data['take_profit']:.2f}
Risk/Reward: {signal_data.get('risk_reward', 0):.1f}R

Technical Setup:
{signal_data.get('setup_description', 'No description provided')}

Provide validation score (0-100) and brief reasoning."""

            loop = asyncio.get_event_loop()
            validation = await loop.run_in_executor(
                None,
                self.validator_agent.run,
                prompt
            )
            
            # Parse score from response (simple heuristic)
            score = 75  # Default
            try:
                # Look for number followed by /100 or "score"
                import re
                match = re.search(r'(\d+)(?:/100|%|\s*(?:score|rating))', validation.lower())
                if match:
                    score = min(100, max(0, int(match.group(1))))
            except:
                pass
            
            return {
                "score": score,
                "reasoning": validation[:200]  # Limit length
            }
            
        except Exception as e:
            print(f"Signal validation error: {e}")
            return {"score": 50, "reasoning": f"Validation error: {str(e)[:50]}"}
    
    async def assess_risk(
        self,
        position_data: Dict[str, Any],
        portfolio_data: Dict[str, Any]
    ) -> Optional[str]:
        """
        Get AI-powered risk assessment for a position.
        
        Args:
            position_data: Position details (size, entry, current price)
            portfolio_data: Portfolio metrics (equity, exposure, open positions)
            
        Returns:
            Risk assessment text
        """
        if not self.enabled:
            return None
        
        try:
            prompt = f"""Assess risk for this position:

Symbol: {position_data['symbol']}
Size: {position_data['shares']} shares
Entry: ${position_data['entry']:.2f}
Current: ${position_data['current_price']:.2f}
P&L: ${position_data.get('unrealized_pnl', 0):.2f}

Portfolio Context:
Equity: ${portfolio_data['equity']:.2f}
Open Positions: {portfolio_data['num_positions']}
Daily P&L: ${portfolio_data.get('daily_pnl', 0):.2f}

Provide risk assessment and recommendations."""

            loop = asyncio.get_event_loop()
            assessment = await loop.run_in_executor(
                None,
                self.risk_agent.run,
                prompt
            )
            
            return assessment
            
        except Exception as e:
            print(f"Risk assessment error: {e}")
            return None


# Global instance
_swarms_analyzer: Optional[SwarmsAnalyzer] = None


def get_swarms_analyzer() -> SwarmsAnalyzer:
    """Get or create the global Swarms analyzer instance."""
    global _swarms_analyzer
    if _swarms_analyzer is None:
        _swarms_analyzer = SwarmsAnalyzer()
    return _swarms_analyzer
