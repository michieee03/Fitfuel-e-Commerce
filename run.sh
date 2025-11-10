#!/bin/bash

# FitFuel Flask Application Startup Script

echo "==================================="
echo "  FitFuel Python/Flask Application"
echo "==================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "⚠ Virtual environment not found!"
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
    echo ""
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Check if dependencies are installed
if ! python -c "import flask" 2>/dev/null; then
    echo "⚠ Dependencies not installed!"
    echo "Installing dependencies..."
    pip install -r requirements.txt
    echo "✓ Dependencies installed"
    echo ""
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠ .env file not found!"
    echo "Please create .env file with your configuration"
    echo "You can copy .env.example:"
    echo "  cp .env.example .env"
    echo ""
    exit 1
fi

# Check if database is initialized
echo "Checking database connection..."
python -c "from app import create_app; from models import db; app = create_app(); app.app_context().push(); db.engine.connect()" 2>/dev/null

if [ $? -ne 0 ]; then
    echo "⚠ Database not accessible or not initialized"
    read -p "Do you want to initialize the database now? (y/n) " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        python init_db.py
    fi
fi

echo ""
echo "==================================="
echo "  Starting Flask Application"
echo "==================================="
echo ""
echo "Server will be available at:"
echo "  http://localhost:5000"
echo ""
echo "Default admin credentials:"
echo "  Username: admin"
echo "  Password: admin123"
echo ""
echo "Press CTRL+C to stop the server"
echo ""
echo "==================================="
echo ""

# Run the application
python app.py

