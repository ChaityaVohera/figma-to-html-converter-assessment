#!/bin/bash

# Quick run script for the Figma to HTML/CSS Converter

echo "======================================"
echo "Starting Figma to HTML/CSS Converter"
echo "======================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Running setup..."
    ./setup.sh
fi

# Activate virtual environment
source venv/bin/activate

# Check for .env file
if [ ! -f .env ]; then
    echo "❌ .env file not found!"
    echo "Please copy .env.example to .env and add your credentials."
    exit 1
fi

# Check if API token is set
if grep -q "your-figma-api-token-here" .env; then
    echo "❌ Please update your Figma API token in .env file"
    exit 1
fi

# Run the converter
echo "Running converter..."
python example_usage.py

# Deactivate virtual environment
deactivate

echo ""
echo "======================================"
echo "Conversion Complete!"
echo "======================================"
echo ""
echo "Check the output/ directory for your HTML and CSS files."
echo "To view the result, open: output/figma-design.html"
echo ""

# Offer to open in browser
read -p "Would you like to open the output in your browser? (y/n) " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        open output/figma-design.html
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        xdg-open output/figma-design.html
    elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
        # Windows
        start output/figma-design.html
    fi
fi