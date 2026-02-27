#!/bin/bash
# Download whisper models for AudioScribe

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
WHISPER_DIR="$PROJECT_ROOT/external/whisper.cpp"
MODELS_DIR="$WHISPER_DIR/models"

if [ ! -d "$WHISPER_DIR" ]; then
    echo "Error: whisper.cpp not found. Run setup_dependencies.sh first."
    exit 1
fi

cd "$MODELS_DIR"

echo "=== Downloading Whisper Models ==="
echo "Model directory: $MODELS_DIR"
echo ""

# Download small.en model (recommended for English)
echo "Downloading small.en model (~466 MB)..."
./download-ggml-model.sh small.en

# Generate Core ML encoder (optional but recommended for Apple Silicon)
echo ""
echo "Generating Core ML encoder for Apple Silicon optimization..."
if [ -f "generate-coreml-model.sh" ]; then
    ./generate-coreml-model.sh small.en
    echo "✓ Core ML encoder generated"
else
    echo "Warning: generate-coreml-model.sh not found, skipping Core ML"
fi

# Update config with model path
MODEL_PATH="$MODELS_DIR/ggml-small.en.bin"
CONFIG_FILE="$PROJECT_ROOT/config/audioscribe.toml"

if [ -f "$CONFIG_FILE" ]; then
    sed -i.bak "s|model_path = .*|model_path = \"$MODEL_PATH\"|" "$CONFIG_FILE"
    rm -f "$CONFIG_FILE.bak"
    echo ""
    echo "✓ Model downloaded: $MODEL_PATH"
    echo "✓ Configuration updated"
else
    echo ""
    echo "✓ Model downloaded: $MODEL_PATH"
    echo "Warning: Config file not found at $CONFIG_FILE"
fi
