#!/bin/bash
set -e

echo "Running tests..."
pytest tests/ -v

echo ""
echo "All tests passed!"
