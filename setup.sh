#!/bin/bash

# Figma to HTML/CSS Converter - Setup Script
# This script helps set up the environment for the converter

echo "======================================"
echo "Figma to HTML/CSS Converter Setup"
echo "======================================"
echo ""

# Check Python version
echo "Checking Python installation..."
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
    PIP_CMD="pip3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
    PIP_CMD="pip"
else
    echo "❌ Python is not installed. Please install Python 3.7+ first."
    exit 1
fi

PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | grep -oE '[0-9]+\.[0-9]+')
echo "✅ Found Python version: $PYTHON_VERSION"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
$PYTHON_CMD -m venv venv
echo "✅ Virtual environment created"
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt
echo "✅ Dependencies installed"
echo ""

# Create output directory
echo "Creating output directory..."
mkdir -p output
echo "✅ Output directory created"
echo ""

# Check for .env file
if [ ! -f .env ]; then
    echo "Setting up environment variables..."
    cp .env.example .env
    echo "✅ Created .env file from template"
    echo ""
    echo "⚠️  IMPORTANT: Please edit the .env file and add your:"
    echo "   1. Figma API Token"
    echo "   2. Figma File Key"
    echo ""
    echo "To get your Figma API token:"
    echo "1. Go to https://www.figma.com/settings"
    echo "2. Navigate to 'Personal access tokens'"
    echo "3. Create a new token"
    echo ""
    read -p "Press Enter to open .env file in your default editor..."
    ${EDITOR:-nano} .env
else
    echo "✅ .env file already exists"
fi

echo ""
echo "======================================"
echo "Setup Complete!"
echo "======================================"
echo ""
echo "To run the converter:"
echo "  1. Activate the virtual environment: source venv/bin/activate"
echo "  2. Run the converter: python example_usage.py"
echo ""
echo "Or simply run: ./run.sh"