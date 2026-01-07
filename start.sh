#!/bin/bash
# AETHER Quick Start Script for Linux/Mac

echo "======================================"
echo "AETHER v1.0 'Stylus' - Quick Start"
echo "======================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 is not installed"
    echo "Please install Python 3.10 or higher"
    exit 1
fi

echo "[1/4] Checking Python version..."
python3 --version

echo ""
echo "[2/4] Installing dependencies..."
pip3 install -r requirements.txt

echo ""
echo "[3/4] Checking configuration..."
if [ ! -f .env ]; then
    echo "[WARN] No .env file found"
    echo "Creating .env from template..."
    cp .env.example .env
    echo ""
    echo "========================================"
    echo "IMPORTANT: Please edit .env file and add your OpenRouter API key"
    echo "Get your key at: https://openrouter.ai/keys"
    echo "========================================"
    echo ""
    read -p "Press Enter to continue..."
else
    echo "[OK] .env file exists"
fi

echo ""
echo "[4/4] Starting AETHER server..."
echo ""
echo "========================================"
echo "Server will start at: http://localhost:8000"
echo "Press Ctrl+C to stop the server"
echo "========================================"
echo ""

python3 -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
