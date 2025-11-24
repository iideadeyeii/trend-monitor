#!/bin/bash
# Trend Monitor - Web UI Launcher
# Starts the Gradio web interface on port 7880

echo "🚀 Starting Trend Monitor Web UI..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Change to script directory
cd "$(dirname "$0")"

# Activate conda environment
source ~/miniconda3/bin/activate
conda activate agentic

# Check if required packages are installed
echo "📦 Checking dependencies..."
python -c "import gradio, aiohttp, feedparser" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "❌ Missing dependencies. Installing..."
    pip install gradio aiohttp feedparser python-dotenv
fi

# Check if .env exists
if [ ! -f "config/.env" ]; then
    echo "⚠️  Warning: config/.env not found"
    echo "   Copy config/.env.template to config/.env and configure your API keys"
    echo ""
fi

# Create output directory if it doesn't exist
mkdir -p output

echo "✅ Environment ready"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🌐 Starting Gradio web interface..."
echo ""
echo "📍 Access the interface at:"
echo "   Local:   http://localhost:7880"
echo "   Network: http://192.168.1.232:7880"
echo ""
echo "Press Ctrl+C to stop the server"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Run the Gradio app
python gradio_app.py
