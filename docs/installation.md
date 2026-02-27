# AudioScribe Installation Guide

This guide provides detailed instructions for setting up AudioScribe on macOS.

## System Requirements

- **Operating System**: macOS 15.0 or later
- **Python**: 3.11 or higher
- **Xcode Command Line Tools**: Required for building dependencies
- **Disk Space**: ~2GB (whisper models, dependencies, virtual environment)

## Quick Installation

If you want to get started quickly:

```bash
git clone https://github.com/alanbanks229/AudioScribe.git
cd AudioScribe
./scripts/setup_dependencies.sh
./scripts/download_models.sh
./scripts/validate_setup.sh
```

## Detailed Installation Steps

### Step 1: Install Prerequisites

#### Install Xcode Command Line Tools

```bash
xcode-select --install
```

If already installed, verify:

```bash
xcode-select -p
# Should output: /Library/Developer/CommandLineTools
```

#### Verify Python Version

```bash
python3 --version
# Should be 3.11 or higher
```

### Step 2: Clone Repository

```bash
cd ~/Documents
git clone https://github.com/alanbanks229/AudioScribe.git
cd AudioScribe
```

### Step 3: Set Up External Dependencies

AudioScribe requires two external components:

1. **AudioTee** - Captures system audio via Core Audio taps
2. **whisper.cpp** - Local speech-to-text engine

Run the automated setup script:

```bash
./scripts/setup_dependencies.sh
```

This script will:
- Create an `external/` directory
- Clone and build AudioTee
- Clone and build whisper.cpp with Core ML support
- Update your configuration file with correct paths

#### What Gets Built

**AudioTee:**
- Location: `external/audiotee/`
- Binary: `external/audiotee/.build/arm64-apple-macosx/release/audiotee`
- Build time: ~2-3 minutes

**whisper.cpp:**
- Location: `external/whisper.cpp/`
- Binary: `external/whisper.cpp/build/bin/whisper-cli`
- Build time: ~5-10 minutes
- Features: Core ML acceleration for Apple Silicon

### Step 4: Download Whisper Models

```bash
./scripts/download_models.sh
```

This will:
- Download the small.en model (~466 MB)
- Generate Core ML encoder for Apple Silicon optimization (~500 MB)
- Update configuration with model paths

**Model Storage:**
- Base model: `external/whisper.cpp/models/ggml-small.en.bin`
- Core ML encoder: `external/whisper.cpp/models/ggml-small.en-encoder.mlmodelc/`

### Step 5: Create Python Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

Your prompt should now show `(venv)`.

### Step 6: Install Python Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- PyQt6 (GUI framework)
- numpy (numerical processing)
- tomli (configuration parsing)

### Step 7: Validate Installation

```bash
./scripts/validate_setup.sh
```

This will run through all checkpoints:
1. Python environment check
2. Configuration validation
3. AudioTee test (10 seconds)
4. Transcription test (30 seconds)
5. Full pipeline test (30 seconds)

If all checks pass, AudioScribe is ready to use!

## Checkpoint Details

### Checkpoint A: System Audio Ingest

Tests AudioTee audio capture:

```bash
audioscribe-cli --config config/audioscribe.toml test-audio-capture --duration 10
```

**Expected output:**
```json
{
  "effective_sample_rate": 16000,
  "total_samples": 160000,
  "duration_sec": 10.0
}
```

### Checkpoint B: Local Transcription

Tests whisper.cpp transcription:

```bash
audioscribe-cli --config config/audioscribe.toml test-transcription --duration 30
```

**Expected output:**
```json
{"start_ms": 0, "end_ms": 2000, "text": "Hello world"}
{"start_ms": 2000, "end_ms": 4500, "text": "This is a test"}
```

### Checkpoint C: Full Pipeline

Tests complete diarization pipeline:

```bash
audioscribe-cli --config config/audioscribe.toml test-pipeline --duration 30
```

**Expected output:**
```json
{
  "start_ms": 0,
  "end_ms": 2000,
  "text": "Hello world",
  "speaker_id": "Speaker_0",
  "mode": "turn_based",
  "confidence": 0.95,
  "source": "whisper_cpp"
}
```

## Manual Setup (Alternative)

If the automated scripts don't work, you can set up manually:

### Build AudioTee Manually

```bash
mkdir -p external
cd external
git clone https://github.com/makeusabrew/audiotee.git
cd audiotee
swift build -c release
```

### Build whisper.cpp Manually

```bash
cd external
git clone https://github.com/ggerganov/whisper.cpp.git
cd whisper.cpp
WHISPER_COREML=1 make
```

### Download Models Manually

```bash
cd external/whisper.cpp/models
./download-ggml-model.sh small.en
./generate-coreml-model.sh small.en
```

### Update Configuration Manually

Edit `config/audioscribe.toml` and set:

```toml
[audio]
audiotee_bin = "/full/path/to/external/audiotee/.build/arm64-apple-macosx/release/audiotee"

[stt]
whisper_bin = "/full/path/to/external/whisper.cpp/build/bin/whisper-cli"
model_path = "/full/path/to/external/whisper.cpp/models/ggml-small.en.bin"
```

## Permissions

AudioScribe requires **BOTH** macOS permissions to function properly:

### Screen Recording Permission

Required for audio loopback capture.

**Grant permission:**
1. Open **System Settings** → **Privacy & Security** → **Screen Recording**
2. Enable checkbox for your Terminal app (Terminal, iTerm2, etc.)
3. Restart terminal after granting permission

### Microphone Permission

Required for audio input.

**Grant permission:**
1. Open **System Settings** → **Privacy & Security** → **Microphone**
2. Enable checkbox for your Terminal app (Terminal, iTerm2, etc.)
3. Restart terminal after granting permission

**Test permissions:**
```bash
python scripts/test_audio.py
```

This diagnostic tool will show if audio is being captured correctly.

## Troubleshooting

### Build Errors

**Swift not found:**
```bash
xcode-select --install
```

**Make not found:**
```bash
xcode-select --install
```

### Audio Capture Issues

**No audio captured (silent output):**
- Check Screen Recording permission
- Ensure audio is playing during test
- Try restarting Terminal

**Low audio levels:**
- Increase system volume
- Check input device selection
- Verify AudioTee is capturing the correct device

### Transcription Issues

**No transcription output:**
- Verify whisper model downloaded
- Check model path in config
- Ensure audio has speech (not just music/noise)

**Slow transcription:**
- Verify Core ML encoder generated
- Check CPU usage (whisper is compute-intensive)
- Consider using smaller model for faster processing

### Import Errors

**ModuleNotFoundError:**
```bash
source venv/bin/activate
pip install -r requirements.txt
```

**audioscribe module not found:**
Ensure you're running from the project root:
```bash
cd /path/to/AudioScribe
audioscribe-gui
```

## Next Steps

Once installation is complete:

1. Review [Configuration Guide](configuration.md) to customize settings
2. Read [Architecture Guide](architecture.md) to understand the system
3. Launch the GUI: `audioscribe-gui`
4. See [Troubleshooting Guide](troubleshooting.md) for common issues

## Uninstallation

To remove AudioScribe:

```bash
# Delete project directory
rm -rf /path/to/AudioScribe

# Python dependencies are isolated in venv/ (already removed)
# No system-wide changes were made
```
