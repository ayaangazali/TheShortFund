# Swarms OMI - AI Trading Platform

An AI-powered trading system that uses Google Gemini agents to analyze markets and execute trades automatically with real-time data and automated risk management.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.13-blue.svg)
![React](https://img.shields.io/badge/react-18-blue.svg)

## 🚀 Features

- **🤖 AI-Powered Analysis**: 3 concurrent Gemini agents (MarketAnalyzer, SignalValidator, RiskAssessor) working in parallel
- **📊 Real-Time Data**: Yahoo Finance integration for actual Apple stock data + WebSocket streaming
- **⚡ Auto-Trading**: Automatic position closing with stop-loss, take-profit, and time-stop exits
- **💾 P&L Tracking**: Full trade history with entry/exit prices, R-multiples, and timestamps in SQLite
- **🎨 Modern UI**: Dark glassmorphism design with real-time updates
- **📈 Swing Scan**: AI-generated trading signals with confidence scores and analysis

## 🏗️ Architecture

```
┌─────────────────┐
│  React Frontend │ ──WebSocket──┐
│   (TypeScript)  │               │
└─────────────────┘               ▼
                            ┌──────────────┐
                            │ FastAPI      │
                            │ Backend      │
                            └──────┬───────┘
                                   │
                    ┌──────────────┼──────────────┐
                    │              │              │
              ┌─────▼─────┐  ┌────▼────┐  ┌─────▼─────┐
              │  Market   │  │ Signal  │  │   Risk    │
              │ Analyzer  │  │Validator│  │ Assessor  │
              │ (Gemini)  │  │(Gemini) │  │ (Gemini)  │
              └───────────┘  └─────────┘  └───────────┘
                                   │
                    ┌──────────────┼──────────────┐
                    │              │              │
              ┌─────▼─────┐  ┌────▼────┐  ┌─────▼─────┐
              │  yfinance │  │  Mock   │  │  SQLite   │
              │   Data    │  │  Data   │  │    DB     │
              └───────────┘  └─────────┘  └───────────┘
```

## 📦 Tech Stack

### Frontend
- React 18 + TypeScript 5
- Vite (build tool)
- TailwindCSS (styling)
- Recharts (charts)
- WebSocket client

### Backend
- Python 3.13
- FastAPI (REST + WebSocket)
- Swarms (multi-agent framework)
- Google Gemini 2.0 Flash
- yfinance (real market data)
- SQLite (persistence)

## 🛠️ Installation

### Prerequisites
- Python 3.13+
- Node.js 18+
- Google AI API Key ([Get one here](https://aistudio.google.com/app/apikey))

### Backend Setup

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Add your Google AI API key to .env
# GEMINI_API_KEY=your_api_key_here
# DATA_PROVIDER=historical  # Use 'historical' for real data, 'mock' for testing
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

### Start the Application

```bash
# Terminal 1 - Backend
cd backend
python main.py

# Terminal 2 - Frontend
cd frontend
npm run dev
```

Visit `http://localhost:5173` to access the application.

## 📖 Usage

### Dashboard
- View real-time positions and P&L
- Monitor open trades with current profit/loss
- Track daily/weekly performance metrics

### Swing Scan
- Get AI-generated trading signals for Apple stock
- View entry/exit points with confidence scores
- Analyze market conditions and trade rationale

### Trading
- System automatically opens positions based on AI signals
- Positions close automatically when:
  - Stop-loss is hit (risk management)
  - Take-profit target reached (profit taking)
  - Time-stop triggered (time-based exit)
- All trades saved to database with full metrics

## 🔧 Configuration

### Environment Variables (Backend)

```env
# API Keys
GEMINI_API_KEY=your_google_ai_api_key

# Data Provider
DATA_PROVIDER=historical  # Options: 'historical', 'mock', 'polygon'

# Server
PORT=8000
```

### Data Providers

- **historical**: Real Apple stock data from Yahoo Finance (recommended for production)
- **mock**: Fast random walk data (good for testing without API calls)
- **polygon**: Premium data from Polygon.io (requires API key)

## 📊 Features Deep Dive

### Concurrent Workflow
The system uses Swarms' `ConcurrentWorkflow` to run 3 AI agents in parallel:
1. **MarketAnalyzer**: Analyzes price action, trends, and patterns
2. **SignalValidator**: Validates trading signals and confirms setups
3. **RiskAssessor**: Evaluates risk/reward and position sizing

This parallel execution is ~3x faster than sequential analysis.

### Automatic Position Management
Every price update triggers exit checks:
- **Stop-loss**: Protects against excessive losses
- **Take-profit**: Locks in profits at target
- **Time-stop**: Exits stale positions

Logs show real-time activity:
```
🔴 AUTO-CLOSED: AAPL LONG - Entry: $178.45, Exit: $185.80, P&L: $735.00 (2.1R)
💾 Trade saved to database: AAPL - P&L: $735.00
```

### Database Schema
All trades stored with:
- Symbol, side (long/short)
- Entry/exit prices and timestamps
- P&L ($ and R-multiple)
- Agent that generated the signal
- Position size and fees

## 🧪 Development

### Project Structure
```
swarms-omi/
├── backend/
│   ├── data/              # Data providers (yfinance, mock, polygon)
│   ├── db/                # SQLite models and queries
│   ├── routers/           # FastAPI endpoints
│   ├── trading/           # Paper trading simulator
│   ├── utils/             # Swarms integration
│   └── main.py            # FastAPI app
├── frontend/
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── pages/         # Dashboard, SwingScan
│   │   └── App.tsx
│   └── package.json
└── README.md
```

### Running Tests
```bash
# Backend
cd backend
pytest

# Frontend
cd frontend
npm test
```

## � Documentation

- [Concurrent Workflow Guide](CONCURRENT_WORKFLOW.md) - How parallel agents work
- [Real Data & Auto-Close](REAL_DATA_AUTO_CLOSE.md) - Historical data + automation details

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

This is a paper trading system for educational purposes only. It does not execute real trades or connect to live brokerage accounts. Always do your own research and consult with financial advisors before making real investment decisions.

## 🙏 Acknowledgments

- [Swarms Framework](https://github.com/kyegomez/swarms) - Multi-agent orchestration
- [Google Gemini](https://deepmind.google/technologies/gemini/) - AI language model
- [yfinance](https://github.com/ranaroussi/yfinance) - Market data
- [FastAPI](https://fastapi.tiangolo.com/) - Web framework
- [React](https://react.dev/) - UI framework

---

Built with ❤️ using AI agents and real market data


## 📝 License

MIT License - see LICENSE file for details

## 🤝 Contributing

Contributions welcome! Please read CONTRIBUTING.md for guidelines.

## ⚠️ Disclaimer

This is a demo application for educational purposes only. Not financial advice. Trade at your own risk.
