#!/bin/bash
set -e

echo "Installing EdgeLake MCP Server..."

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install package in development mode
pip install -e .

echo ""
echo "Installation complete!"
echo "Run: edgelake-mcp-server"
echo ""
echo "Or activate the venv first:"
echo "  source venv/bin/activate"
echo "  edgelake-mcp-server"
