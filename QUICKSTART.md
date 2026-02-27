# AudioScribe Quick Start

Get AudioScribe up and running in 30-45 minutes.

## Before You Begin (2 minutes)

Prerequisites checklist:

- [ ] **macOS 15.0 or later** - Check version: `sw_vers`
- [ ] **Python 3.11+** - Check version: `python3 --version`
- [ ] **Xcode CLI Tools** - Check: `xcode-select -p`
- [ ] **~2GB disk space** - Check: `df -h`

## Step 1: Clone and Install (5 minutes)

```bash
# Clone repository
git clone https://github.com/alanbanks229/AudioScribe.git
cd AudioScribe

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install AudioScribe
pip install -e .
```

**Validation:**
```bash
audioscribe-cli --help
# Should show CLI help message
```

## Step 2: Build Dependencies (Option A or Option B)

### Option A: Automated (Recommended if available)

```bash
./scripts/setup_dependencies.sh
./scripts/download_models.sh
```

**Note:** Automated scripts may have issues. If they fail, use Option B below.

### Option B: Manual Build (More Reliable)

#### Build AudioTee (10-15 minutes)

```bash
# Create external directory
mkdir -p external
cd external

# Clone and build audiotee
git clone https://github.com/makeusabrew/audiotee.git
cd audiotee
swift build -c release

# Verify build
ls -la .build/arm64-apple-macosx/release/audiotee
# (Intel Macs: use x86_64-apple-macosx instead of arm64-apple-macosx)

# Note the full path - you'll need it later
pwd
```

#### Build whisper.cpp

```bash
# Return to external directory
cd /path/to/AudioScribe/external

# Clone and build whisper.cpp
git clone https://github.com/ggerganov/whisper.cpp.git
cd whisper.cpp

# Build with Core ML support (Apple Silicon)
cmake -B build -DWHISPER_COREML=ON
cmake --build build --config Release

# Intel Macs: Omit Core ML flag
# cmake -B build
# cmake --build build --config Release

# Verify build
ls -la build/bin/whisper-cli
```

#### Download Whisper Model (5-10 minutes)

```bash
# Stay in whisper.cpp directory
cd /path/to/AudioScribe/external/whisper.cpp

# Download small.en model (recommended)
bash ./models/download-ggml-model.sh small.en

# Verify download
ls -lh models/ggml-small.en.bin
# Should show ~465MB file
```

## Step 3: Configure (5 minutes)

```bash
# Return to AudioScribe root
cd /path/to/AudioScribe

# Copy example config
cp config/audioscribe.example.toml config/audioscribe.toml

# Edit configuration file
nano config/audioscribe.toml
```

Update these paths with your actual paths (use absolute paths):

```toml
[audio]
audiotee_bin = "/Users/yourname/Documents/AudioScribe/external/audiotee/.build/arm64-apple-macosx/release/audiotee"

[stt]
whisper_bin = "/Users/yourname/Documents/AudioScribe/external/whisper.cpp/build/bin/whisper-cli"
model_path = "/Users/yourname/Documents/AudioScribe/external/whisper.cpp/models/ggml-small.en.bin"
```

**Tip:** Get full paths using `pwd` in each directory.

## Step 4: Grant Permissions (2 minutes)

AudioScribe requires **BOTH** macOS permissions:

### A. Screen Recording Permission (for audio loopback)

1. Open **System Settings** → **Privacy & Security** → **Screen Recording**
2. Enable checkbox for **Terminal** (or iTerm2, if using that)

### B. Microphone Permission (for audio input)

1. Open **System Settings** → **Privacy & Security** → **Microphone**
2. Enable checkbox for **Terminal** (or iTerm2, if using that)

**Important:** Restart your terminal after granting both permissions.

## Step 5: Test (2 minutes)

```bash
# Activate virtual environment (if not already activated)
source venv/bin/activate

# Test CLI
audioscribe-cli --help

# Test audio capture (play some audio first!)
audioscribe-cli --config config/audioscribe.toml test-audio-capture --duration 5

# Launch GUI
audioscribe-gui
```

## Success Criteria

- ✅ CLI shows help message
- ✅ `test-audio-capture` captures audio samples (> 0 samples)
- ✅ GUI window opens successfully

## If Something Goes Wrong

Common first-run issues:

### Command Not Found: audioscribe-cli

**Cause:** Virtual environment not activated

**Fix:**
```bash
cd /path/to/AudioScribe
source venv/bin/activate
```

### No Audio Captured (0 samples)

**Cause:** Missing macOS permissions

**Fix:**
1. Grant BOTH Screen Recording AND Microphone permissions
2. Restart terminal after granting permissions
3. Try again

### Config File Not Found

**Cause:** config/audioscribe.toml doesn't exist

**Fix:**
```bash
cp config/audioscribe.example.toml config/audioscribe.toml
# Edit with your paths
```

### Binary Not Found

**Cause:** Incorrect paths in config file

**Fix:**
1. Verify binaries exist:
   ```bash
   ls -la /path/to/audiotee
   ls -la /path/to/whisper-cli
   ```
2. Update `config/audioscribe.toml` with correct absolute paths

### More Help

See detailed troubleshooting: [TROUBLESHOOTING.md](docs/troubleshooting.md)

## Next Steps

Once AudioScribe is running:

- **Configure for your use case:** [Configuration Guide](docs/configuration.md)
- **Understand the architecture:** [Architecture Guide](docs/architecture.md)
- **Customize settings:** Edit `config/audioscribe.toml`
- **Report issues:** [GitHub Issues](https://github.com/alanbanks229/AudioScribe/issues)

## Using AudioScribe

### Launch GUI

```bash
cd /path/to/AudioScribe
source venv/bin/activate
audioscribe-gui
```

Click **Start Recording**, play some audio, and watch the transcription appear in real-time!

### Use CLI for Testing

```bash
# Capture and transcribe for 30 seconds
audioscribe-cli --config config/audioscribe.toml test-pipeline --duration 30
```

## Tips

- **Remember to activate the virtual environment** in each new terminal session: `source venv/bin/activate`
- **Use full absolute paths** in the configuration file, not relative paths
- **Intel Mac users:** Replace `arm64-apple-macosx` with `x86_64-apple-macosx` in all paths
- **Play audio while testing** - AudioScribe captures system audio, so something needs to be playing

---

**Need more details?** See the full [Installation Guide](docs/installation.md) and [README](README.md).
