#!/bin/bash
# Validate AudioScribe setup

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_ROOT"

echo "=== AudioScribe Setup Validation ==="
echo ""

# Check Python environment
echo "1. Checking Python environment..."
if [ ! -d "venv" ]; then
    echo "  Creating virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate

if ! pip show audioscribe &> /dev/null; then
    echo "  Installing AudioScribe package and dependencies..."
    pip install -e .

    # Install MLX on Apple Silicon Macs
    if [[ "$(uname -m)" == "arm64" ]]; then
        echo "  Detected Apple Silicon (M1/M2/M3), installing MLX framework..."
        pip install -e ".[mlx]"
    fi
fi
echo "  ✓ Python environment OK"

# Check config file
echo ""
echo "2. Checking configuration..."
CONFIG_FILE="config/audioscribe.toml"
if [ ! -f "$CONFIG_FILE" ]; then
    echo "  ✗ Config file not found: $CONFIG_FILE"
    exit 1
fi
echo "  ✓ Configuration file exists"

# Test AudioTee
echo ""
echo "3. Testing AudioTee (10 seconds)..."
audioscribe-cli --config "$CONFIG_FILE" probe-audiotee --duration 10
echo "  ✓ AudioTee working"

# Test transcription
echo ""
echo "4. Testing transcription (30 seconds)..."
audioscribe-cli --config "$CONFIG_FILE" transcribe-live --duration 30
echo "  ✓ Transcription working"

# Test full pipeline
echo ""
echo "5. Testing full pipeline (30 seconds)..."
audioscribe-cli --config "$CONFIG_FILE" run-pipeline --duration 30
echo "  ✓ Pipeline working"

echo ""
echo "=== All Checks Passed ==="
echo "AudioScribe is ready to use!"
echo ""
echo "Launch GUI:"
echo "  source venv/bin/activate"
echo "  audioscribe-gui"
