#!/bin/bash
# Setup script for AudioScribe external dependencies

set -e  # Exit on error

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
DEPS_DIR="$PROJECT_ROOT/external"

echo "=== AudioScribe Dependency Setup ==="
echo "This script will build audiotee and whisper.cpp"
echo "Dependencies directory: $DEPS_DIR"
echo ""

# Create deps directory
mkdir -p "$DEPS_DIR"
cd "$DEPS_DIR"

# Check for required tools
if ! command -v swift &> /dev/null; then
    echo "Error: Swift not found. Install Xcode Command Line Tools:"
    echo "  xcode-select --install"
    exit 1
fi

if ! command -v make &> /dev/null; then
    echo "Error: make not found. Install Xcode Command Line Tools:"
    echo "  xcode-select --install"
    exit 1
fi

# Build AudioTee
echo "=== Building AudioTee ==="
if [ ! -d "audiotee" ]; then
    echo "Cloning audiotee repository..."
    git clone https://github.com/makeusabrew/audiotee.git
else
    echo "audiotee already exists, pulling latest..."
    cd audiotee
    git pull
    cd ..
fi

cd audiotee
echo "Building audiotee..."
swift build -c release
AUDIOTEE_BIN="$(pwd)/.build/arm64-apple-macosx/release/audiotee"

if [ -f "$AUDIOTEE_BIN" ]; then
    echo "✓ AudioTee built successfully: $AUDIOTEE_BIN"
else
    echo "✗ AudioTee build failed"
    exit 1
fi
cd "$DEPS_DIR"

# Build whisper.cpp
echo ""
echo "=== Building whisper.cpp ==="
if [ ! -d "whisper.cpp" ]; then
    echo "Cloning whisper.cpp repository..."
    git clone https://github.com/ggerganov/whisper.cpp.git
else
    echo "whisper.cpp already exists, pulling latest..."
    cd whisper.cpp
    git pull
    cd ..
fi

cd whisper.cpp
echo "Building whisper.cpp with Core ML support..."
make clean
WHISPER_COREML=1 make

WHISPER_BIN="$(pwd)/build/bin/whisper-cli"
if [ -f "$WHISPER_BIN" ]; then
    echo "✓ whisper.cpp built successfully: $WHISPER_BIN"
else
    echo "✗ whisper.cpp build failed"
    exit 1
fi

# Update config file
echo ""
echo "=== Updating Configuration ==="
CONFIG_FILE="$PROJECT_ROOT/config/audioscribe.toml"

# Create config if it doesn't exist
if [ ! -f "$CONFIG_FILE" ]; then
    if [ -f "$PROJECT_ROOT/config/audioscribe.example.toml" ]; then
        cp "$PROJECT_ROOT/config/audioscribe.example.toml" "$CONFIG_FILE"
    fi
fi

# Update paths in config (simple sed replacement)
if [ -f "$CONFIG_FILE" ]; then
    sed -i.bak "s|audiotee_bin = .*|audiotee_bin = \"$AUDIOTEE_BIN\"|" "$CONFIG_FILE"
    sed -i.bak "s|whisper_bin = .*|whisper_bin = \"$WHISPER_BIN\"|" "$CONFIG_FILE"
    rm -f "$CONFIG_FILE.bak"
    echo "✓ Configuration updated: $CONFIG_FILE"
fi

echo ""
echo "=== Setup Complete ==="
echo "Next steps:"
echo "1. Download whisper model:"
echo "   $PROJECT_ROOT/scripts/download_models.sh"
echo ""
echo "2. Run validation:"
echo "   $PROJECT_ROOT/scripts/validate_setup.sh"
