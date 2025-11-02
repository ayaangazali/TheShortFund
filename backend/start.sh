#!/bin/bash
# Start the backend server in virtual environment

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🚀 Starting Swarms Finance Backend...${NC}"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Run ./setup.sh first to set up the project."
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found. Creating from template..."
    cp .env.example .env
    echo "📝 Please edit .env and add your API keys before starting."
    exit 1
fi

echo -e "${GREEN}✅ Virtual environment activated${NC}"
echo -e "${BLUE}📡 Starting FastAPI server...${NC}"
echo ""

# Start the server
python app.py
