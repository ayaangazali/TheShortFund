#!/bin/bash
# Start the frontend development server

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🚀 Starting Swarms Finance Frontend...${NC}"

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "❌ node_modules not found!"
    echo "Run ./setup.sh first to set up the project."
    exit 1
fi

echo -e "${GREEN}✅ Dependencies found${NC}"
echo -e "${BLUE}📡 Starting Vite dev server...${NC}"
echo ""
echo "Frontend will be available at: http://localhost:5173"
echo ""

# Start the dev server
npm run dev
