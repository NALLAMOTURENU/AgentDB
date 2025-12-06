#!/bin/bash

# Run script for Felix the Database Cat

echo "🐱 Starting Felix the Database Cat..."
echo ""

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Please create it first with: python3 -m venv .venv"
    exit 1
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "❌ .env file not found!"
    echo "Please create a .env file with your credentials:"
    echo "  - ANTHROPIC_API_KEY (for Felix & Router)"
    echo "  - GOOGLE_API_KEY (for The Professor)"
    echo "  - SUPABASE_URL"
    echo "  - SUPABASE_KEY"
    exit 1
fi

# Activate virtual environment
echo "✓ Activating virtual environment..."
source .venv/bin/activate

# Check if dependencies are installed
if ! python -c "import chainlit" 2>/dev/null; then
    echo "❌ Dependencies not installed!"
    echo "Installing dependencies..."
    pip install -r requirements.txt
fi

# Run the application
echo "✓ Starting Chainlit server..."
echo ""
chainlit run main.py -w

