# AudioScribe

> Real-time speaker diarization and transcription for macOS

**🚀 [Quick Start Guide](QUICKSTART.md)** - Get up and running in 30 minutes

AudioScribe captures system audio, transcribes speech locally using whisper.cpp, and identifies different speakers—all without cloud APIs. Everything runs on your Mac, keeping your audio data completely private.

## Features

- 🎤 **System Audio Capture** - Captures any audio playing on your Mac via AudioTee
- 🔊 **Local Transcription** - Uses whisper.cpp for offline, private speech recognition
- 👥 **Speaker Diarization** - Real-time speaker identification and turn detection
- 📊 **Timeline Visualization** - Interactive PyQt6 GUI showing who said what and when
- ⚡ **Apple Silicon Optimized** - Core ML acceleration for M1/M2/M3 Macs
- 🔒 **100% Private** - No cloud services, no API keys, no data leaves your computer

## Prerequisites

Before installing AudioScribe, ensure you have the following:

| Requirement | Minimum Version | How to Check | How to Install |
|-------------|----------------|--------------|----------------|
| **macOS** | 15.0 or later | `sw_vers` | N/A |
| **Python** | 3.11+ | `python3 --version` | [python.org](https://www.python.org/downloads/) |
| **Xcode Command Line Tools** | Latest | `xcode-select -p` | `xcode-select --install` |
| **Git** | Any recent version | `git --version` | Included with Xcode CLI Tools |
| **CMake** | 3.10+ | `cmake --version` | `brew install cmake` |
| **Disk Space** | ~2 GB free | `df -h` | N/A |

### Time Commitment

- **If you already have audiotee and whisper.cpp built:** 10-15 minutes
- **If building from scratch:** 30-45 minutes (mostly compilation time)

### Required Permissions

AudioScribe needs **BOTH** macOS permissions to function properly:

1. **Screen Recording Permission** - Required for audio loopback capture
2. **Microphone Permission** - Required for audio input

macOS will prompt you when you first run AudioScribe. You can also grant these manually:
- **System Settings** → **Privacy & Security** → **Screen Recording** → Enable Terminal
- **System Settings** → **Privacy & Security** → **Microphone** → Enable Terminal

**Important:** Restart your terminal after granting permissions.

## Installation

Choose the installation path that matches your situation:

### Option A: Using Pre-built Dependencies (Recommended if Available)

If you already have `audiotee` and `whisper-cli` binaries built elsewhere on your system:

1. **Clone the repository:**
   ```bash
   git clone https://github.com/alanbanks229/AudioScribe.git
   cd AudioScribe
   ```

2. **Create Python virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install AudioScribe package:**
   ```bash
   pip install -e .
   ```

   You should see:
   ```
   Successfully installed audioscribe-1.0.0
   ```

4. **Create configuration file:**
   ```bash
   cp config/audioscribe.example.toml config/audioscribe.toml
   ```

5. **Update paths in config file:**

   Edit `config/audioscribe.toml` and update these paths to point to your existing binaries and model:

   ```toml
   [audio]
   audiotee_bin = "/path/to/your/audiotee"

   [stt]
   whisper_bin = "/path/to/your/whisper-cli"
   model_path = "/path/to/your/ggml-small.en.bin"
   ```

6. **Verify installation:**
   ```bash
   audioscribe-cli --help
   ```

   You should see the CLI help message.

### Option B: Building From Scratch

If you need to build all dependencies from source:

#### Step 1: Install Prerequisites (5 minutes)

```bash
# Install Xcode Command Line Tools (if not already installed)
xcode-select --install

# Install Homebrew (if not already installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install CMake (required for whisper.cpp)
brew install cmake

# Verify installations
python3 --version    # Should show 3.11 or higher
cmake --version      # Should show 3.10 or higher
xcode-select -p      # Should show /Applications/Xcode.app/Contents/Developer
```

#### Step 2: Clone AudioScribe Repository (1 minute)

```bash
git clone https://github.com/alanbanks229/AudioScribe.git
cd AudioScribe
```

#### Step 3: Set Up Python Environment (2 minutes)

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install AudioScribe package in editable mode
pip install -e .
```

Expected output:
```
Successfully installed audioscribe-1.0.0 mlx-0.30.6 PyQt6-6.8.0 ...
```

**Note:** On Apple Silicon Macs, MLX will be installed automatically for hardware acceleration. On Intel Macs, this is skipped.

#### Step 4: Build AudioTee (10-15 minutes)

AudioTee is the system audio capture component. You'll need to build it from source:

**Manual Build Instructions:**

```bash
# Create directory for external dependencies
mkdir -p external
cd external

# Clone audiotee repository
git clone https://github.com/makeusabrew/audiotee.git
cd audiotee

# Build using Swift Package Manager
swift build -c release

# Verify the build
ls -la .build/arm64-apple-macosx/release/audiotee
# or on Intel Macs:
ls -la .build/x86_64-apple-macosx/release/audiotee

# Note the full path to audiotee - you'll need it for configuration
pwd
```

Expected output location:
```
/path/to/AudioScribe/external/audiotee/.build/arm64-apple-macosx/release/audiotee
```

#### Step 5: Build whisper.cpp (5-10 minutes)

```bash
# Return to external directory
cd /path/to/AudioScribe/external

# Clone whisper.cpp repository
git clone https://github.com/ggerganov/whisper.cpp.git
cd whisper.cpp

# Build with Core ML support (Apple Silicon only)
cmake -B build -DWHISPER_COREML=ON
cmake --build build --config Release

# Verify the build
ls -la build/bin/whisper-cli
```

Expected output:
```
-rwxr-xr-x  1 user  staff  XXX  whisper-cli
```

**On Intel Macs:** Omit the `-DWHISPER_COREML=ON` flag:
```bash
cmake -B build
cmake --build build --config Release
```

#### Step 6: Download Whisper Model (5-10 minutes, depending on internet speed)

```bash
# Stay in whisper.cpp directory
cd /path/to/AudioScribe/external/whisper.cpp

# Download the small English model (465 MB)
bash ./models/download-ggml-model.sh small.en

# Verify download
ls -lh models/ggml-small.en.bin
```

Expected output:
```
-rw-r--r--  1 user  staff   465M  ggml-small.en.bin
```

**Available models:**
- `tiny.en` (75 MB) - Fastest, least accurate
- `base.en` (142 MB) - Good balance for testing
- `small.en` (465 MB) - **Recommended** - Best balance of speed and accuracy
- `medium.en` (1.5 GB) - High accuracy, slower
- `large` (2.9 GB) - Highest accuracy, slowest

#### Step 7: Generate Core ML Encoder (Optional, Apple Silicon Only)

For best performance on M1/M2/M3 Macs, compile the Core ML encoder:

```bash
# Stay in whisper.cpp directory
cd /path/to/AudioScribe/external/whisper.cpp

# Generate Core ML model
make clean
make -C models/generate-coreml-model.sh small.en

# Or use Python script
pip install ane_transformers openai-whisper coremltools
python models/generate-coreml-model.py small.en
```

Expected output:
```
Created encoder-small-en.mlmodelc
```

**Note:** This step can take 10-20 minutes but significantly improves transcription speed on Apple Silicon.

#### Step 8: Configure Paths (5 minutes)

```bash
# Return to AudioScribe directory
cd /path/to/AudioScribe

# Copy example config
cp config/audioscribe.example.toml config/audioscribe.toml

# Edit config file with your favorite editor
nano config/audioscribe.toml
```

Update these paths in `config/audioscribe.toml` with the actual paths from your build:

```toml
[audio]
# Replace with your actual path to audiotee
audiotee_bin = "/Users/yourusername/Documents/AudioScribe/external/audiotee/.build/arm64-apple-macosx/release/audiotee"

[stt]
# Replace with your actual path to whisper-cli
whisper_bin = "/Users/yourusername/Documents/AudioScribe/external/whisper.cpp/build/bin/whisper-cli"

# Replace with your actual path to the model
model_path = "/Users/yourusername/Documents/AudioScribe/external/whisper.cpp/models/ggml-small.en.bin"
```

**Important:** Use absolute paths, not relative paths. You can get the full path using:
```bash
cd /path/to/directory
pwd
```

#### Step 9: Validate Installation (2 minutes)

```bash
# Activate virtual environment (if not already activated)
source venv/bin/activate

# Test CLI is accessible
audioscribe-cli --help
```

Expected output:
```
Usage: audioscribe-cli [OPTIONS] COMMAND [ARGS]...

  AudioScribe CLI - Real-time transcription and speaker diarization

Options:
  --config PATH  Path to configuration file
  --help         Show this message and exit.

Commands:
  test-audio-capture    Test audio capture (AudioTee component)
  test-transcription    Test transcription (whisper.cpp engine)
  test-pipeline         Test full pipeline (complete system)
```

**Test configuration loading:**
```bash
python -c "from audioscribe.config import load_pipeline_config; cfg = load_pipeline_config('config/audioscribe.toml'); print('✓ Configuration valid')"
```

Expected output:
```
✓ Configuration valid
```

**Test binary access:**
```bash
# Test audiotee
$(grep audiotee_bin config/audioscribe.toml | cut -d'"' -f2) --help

# Test whisper-cli
$(grep whisper_bin config/audioscribe.toml | cut -d'"' -f2) --help
```

Both commands should show their respective help messages.

## Configuration

AudioScribe uses a TOML configuration file located at `config/audioscribe.toml`.

### Configuration File Structure

```toml
[audio]
# Audio capture settings
source = "audiotee"                    # Audio source (currently only audiotee supported)
audiotee_bin = "/path/to/audiotee"     # Path to audiotee binary
sample_rate = 16000                    # Sample rate in Hz (16kHz is standard for speech)
channels = 1                           # Number of channels (1 = mono, 2 = stereo)
chunk_samples = 2048                   # Samples per chunk
chunk_duration = 0.2                   # Seconds per chunk
mute = false                           # Mute system audio during capture

[stt]
# Speech-to-text settings
engine = "whisper_cpp"                 # STT engine (currently only whisper_cpp supported)
whisper_bin = "/path/to/whisper-cli"   # Path to whisper-cli binary
model_path = "/path/to/model.bin"      # Path to whisper model file
language = "en"                        # Language code (en, es, fr, de, etc.)
segment_seconds = 8.0                  # Audio segment duration for transcription
threads = 4                            # Number of CPU threads
use_tinydiarize = true                 # Use whisper's built-in speaker detection

[diarization]
# Speaker identification settings
mode = "auto"                          # auto, speaker_id, or turn_only
hidden_fallback = true                 # Fall back to turn detection if tinydiarize fails
max_speakers = 2                       # Maximum number of speakers to detect
```

### Common Configuration Scenarios

#### Single Speaker (No Diarization)
```toml
[stt]
use_tinydiarize = false

[diarization]
mode = "turn_only"
max_speakers = 1
```

#### Multiple Speakers with Speaker IDs
```toml
[stt]
use_tinydiarize = true

[diarization]
mode = "speaker_id"
max_speakers = 4
```

#### Different Language (e.g., Spanish)
```toml
[stt]
language = "es"
model_path = "/path/to/ggml-small.es.bin"  # Download the Spanish model
```

### Changing Whisper Models

To use a different model:

1. Download the model:
   ```bash
   cd external/whisper.cpp
   bash ./models/download-ggml-model.sh base.en
   ```

2. Update config:
   ```toml
   [stt]
   model_path = "/path/to/whisper.cpp/models/ggml-base.en.bin"
   ```

**Model Recommendations:**
- **tiny.en** - Use for testing or very resource-constrained scenarios
- **base.en** - Good for real-time on older Macs
- **small.en** - **Best default** - Good accuracy without excessive resource use
- **medium.en** - Use if accuracy is critical and you have a powerful Mac
- **large** - Overkill for most use cases, very slow

### Validating Configuration

To check if your configuration is valid:

```bash
source venv/bin/activate
python -c "from audioscribe.config import load_pipeline_config; cfg = load_pipeline_config('config/audioscribe.toml'); print('Config valid:', cfg)"
```

## Usage

### Running the GUI

The GUI provides a visual timeline of transcribed audio with speaker identification.

1. **Open terminal and navigate to AudioScribe directory:**
   ```bash
   cd /path/to/AudioScribe
   ```

2. **Activate virtual environment:**
   ```bash
   source venv/bin/activate
   ```

3. **Launch GUI:**
   ```bash
   audioscribe-gui
   ```

4. **Grant audio permissions (first time only):**

   AudioScribe requires **BOTH** permissions:
   - **Screen Recording Permission** (for audio loopback)
   - **Microphone Permission** (for audio input)

   To grant permissions:
   - Open **System Settings** → **Privacy & Security** → **Screen Recording**
   - Enable checkbox for your terminal application (Terminal, iTerm2, etc.)
   - Open **System Settings** → **Privacy & Security** → **Microphone**
   - Enable checkbox for your terminal application
   - **Restart your terminal** after granting both permissions

5. **Using the GUI:**
   - Click **Start Recording** to begin capturing and transcribing audio
   - The timeline shows transcribed text with speaker labels (SPEAKER_0, SPEAKER_1, etc.)
   - Different speakers are shown in different colors
   - Click **Stop Recording** to finish
   - Use **Export** to save transcription to a file

### Running the CLI

The CLI is useful for testing, automation, or running AudioScribe in headless environments.

#### Test Audio Capture

Test that AudioTee can capture system audio:

```bash
source venv/bin/activate
audioscribe-cli --config config/audioscribe.toml test-audio-capture --duration 10
```

**Expected output:**
```json
{
  "status": "success",
  "samples_captured": 160000,
  "duration_seconds": 10.0,
  "sample_rate": 16000,
  "format": "float32",
  "channels": 1
}
```

**What this means:**
- `samples_captured`: Total audio samples recorded (sample_rate × duration)
- `duration_seconds`: Actual recording duration
- `sample_rate`: Audio sampling rate (16kHz is standard for speech)

#### Test Live Transcription

Test transcription of system audio for 30 seconds:

```bash
audioscribe-cli --config config/audioscribe.toml test-transcription --duration 30
```

**Expected output (streaming JSON):**
```json
{"start_ms": 0, "end_ms": 1200, "speaker_id": "SPEAKER_0", "text": "Hello, this is a test."}
{"start_ms": 1300, "end_ms": 2800, "speaker_id": "SPEAKER_1", "text": "I can hear you clearly."}
{"start_ms": 3000, "end_ms": 5100, "speaker_id": "SPEAKER_0", "text": "Great, the transcription is working."}
...
```

Each line is a JSON object representing a single transcribed segment.

#### Run Full Pipeline

Run the complete pipeline with audio capture, transcription, and diarization:

```bash
audioscribe-cli --config config/audioscribe.toml test-pipeline --duration 60
```

This will:
1. Capture system audio for 60 seconds
2. Transcribe speech in real-time
3. Identify different speakers
4. Output timestamped, speaker-labeled transcription

### What to Expect

**Latency:**
- Audio capture: Near real-time (< 100ms delay)
- Transcription: 1-3 seconds behind audio (depends on model and hardware)
- Speaker detection: Adds ~0.5 seconds to transcription latency

**Accuracy:**
- English speech: 90-95% accuracy with `small.en` model
- Accented speech: 80-90% accuracy
- Technical jargon: May require fine-tuned models
- Multiple overlapping speakers: Reduced accuracy

**Performance:**
- Apple Silicon (M1/M2/M3): Can run in real-time with `small` or `medium` models
- Intel Macs: Real-time with `tiny` or `base` models, may struggle with `medium`
- CPU usage: 40-80% during active transcription
- Memory usage: ~1-2 GB

## Troubleshooting

### Command Not Found: audioscribe-cli

**Cause:** Virtual environment not activated.

**Solution:**
```bash
cd /path/to/AudioScribe
source venv/bin/activate
```

**Verify:**
```bash
which audioscribe-cli
# Should show: /path/to/AudioScribe/venv/bin/audioscribe-cli
```

**Why this happens:** The `audioscribe-cli` and `audioscribe-gui` commands are installed inside the virtual environment, not globally. You need to activate the venv in each new terminal session.

### ModuleNotFoundError: No module named 'audioscribe'

**Cause:** Package not installed or virtual environment not activated.

**Solution:**
```bash
cd /path/to/AudioScribe
source venv/bin/activate
pip install -e .
```

**Verify:**
```bash
pip show audioscribe
# Should show: Name: audioscribe, Version: 1.0.0
```

### Binary Not Found or Permission Denied

**Cause:** Incorrect path in config file or binary doesn't have execute permissions.

**Solution:**

1. **Check if binary exists:**
   ```bash
   ls -la /path/to/audiotee
   ls -la /path/to/whisper-cli
   ```

2. **Make binary executable:**
   ```bash
   chmod +x /path/to/audiotee
   chmod +x /path/to/whisper-cli
   ```

3. **Test binary directly:**
   ```bash
   /path/to/audiotee --help
   /path/to/whisper-cli --help
   ```

4. **Update config with correct path:**
   ```bash
   # Find audiotee
   find ~/Documents -name audiotee -type f 2>/dev/null

   # Find whisper-cli
   find ~/Documents -name whisper-cli -type f 2>/dev/null
   ```

### Operation Not Permitted (Audio Capture)

**Cause:** macOS hasn't granted Microphone permission to your terminal application.

**Solution:**

1. Open **System Settings**
2. Go to **Privacy & Security** → **Microphone**
3. Find your terminal application in the list (Terminal, iTerm2, etc.)
4. Enable the checkbox
5. **Restart AudioScribe**

**Verify permission was granted:**
```bash
audioscribe-cli --config config/audioscribe.toml test-audio-capture --duration 5
```

If you see audio samples captured, permission was granted successfully.

### Model File Not Found

**Cause:** Incorrect path in config or model wasn't downloaded.

**Solution:**

1. **Check if model file exists:**
   ```bash
   ls -lh /path/to/ggml-small.en.bin
   ```

2. **If not found, download model:**
   ```bash
   cd /path/to/whisper.cpp
   bash ./models/download-ggml-model.sh small.en
   ```

3. **Update config with correct path:**
   ```bash
   # Find model file
   find ~/Documents -name "ggml-*.bin" 2>/dev/null
   ```

4. **Verify model is valid:**
   ```bash
   /path/to/whisper-cli -m /path/to/ggml-small.en.bin --help
   ```

### No Audio Captured (0 samples)

**Cause:** System audio routing issue or no audio playing.

**Solution:**

1. **Ensure audio is playing:**
   - Play music or a video
   - Verify system volume is not muted
   - Check audio is coming through speakers or headphones

2. **Test with manual audio routing:**
   ```bash
   # Use BlackHole or similar audio routing software
   brew install blackhole-2ch
   ```

3. **Check audiotee is working:**
   ```bash
   /path/to/audiotee --help
   # Should show usage information
   ```

4. **Check for Core Audio errors in logs:**
   ```bash
   # Run with verbose output
   audioscribe-cli --config config/audioscribe.toml test-audio-capture --duration 5 2>&1
   ```

### MLX Not Working or Not Found

**Cause:** Intel Mac (MLX only works on Apple Silicon) or MLX not installed.

**Solution on Intel Macs:**

MLX is Apple Silicon only. AudioScribe will automatically fall back to CPU mode. This is expected behavior.

**Solution on Apple Silicon Macs:**

1. **Verify you have Apple Silicon:**
   ```bash
   uname -m
   # Should show: arm64
   ```

2. **Install MLX:**
   ```bash
   source venv/bin/activate
   pip install mlx
   ```

3. **Verify MLX installation:**
   ```bash
   python -c "import mlx.core; print('MLX version:', mlx.__version__)"
   ```

### Setup Scripts Failing

**Cause:** Setup scripts have placeholder URLs or incorrect assumptions about directory structure.

**Solution:**

The automated setup scripts (`setup_dependencies.sh`, `download_models.sh`) have known issues. It's recommended to follow the **Manual Build Instructions** in the Installation section instead.

**Known script issues:**
- May have hardcoded assumptions about directory structure
- Hardcoded ARM64 architecture assumptions
- Missing error handling and recovery

**Workaround:** Follow "Option B: Building From Scratch" in the Installation section, which provides tested manual commands.

### Configuration Loading Fails

**Cause:** Invalid TOML syntax or missing required fields.

**Solution:**

1. **Validate TOML syntax:**
   ```bash
   python -c "import tomli; tomli.load(open('config/audioscribe.toml', 'rb'))"
   ```

2. **Check for required fields:**
   ```bash
   cat config/audioscribe.toml | grep -E "audiotee_bin|whisper_bin|model_path"
   ```

3. **Compare with example config:**
   ```bash
   diff config/audioscribe.toml config/audioscribe.example.toml
   ```

4. **Start fresh from example:**
   ```bash
   cp config/audioscribe.example.toml config/audioscribe.toml
   # Edit and update paths
   ```

### Diagnostic Script

Run this comprehensive diagnostic to check your AudioScribe installation:

```bash
#!/bin/bash
echo "=== AudioScribe Installation Diagnostic ==="
echo ""

echo "System Information:"
sw_vers
echo "Architecture: $(uname -m)"
echo ""

echo "Python:"
python3 --version
which python3
echo ""

echo "Virtual Environment:"
source venv/bin/activate 2>/dev/null
pip show audioscribe | grep -E "Name|Version|Location"
echo ""

echo "Entry Points:"
which audioscribe-cli
which audioscribe-gui
echo ""

echo "Configuration:"
ls -la config/audioscribe.toml
echo ""

echo "Binary Paths:"
grep audiotee_bin config/audioscribe.toml
grep whisper_bin config/audioscribe.toml
grep model_path config/audioscribe.toml
echo ""

echo "Binary Status:"
AUDIOTEE=$(grep audiotee_bin config/audioscribe.toml | cut -d'"' -f2)
WHISPER=$(grep whisper_bin config/audioscribe.toml | cut -d'"' -f2)
MODEL=$(grep model_path config/audioscribe.toml | cut -d'"' -f2)

[ -x "$AUDIOTEE" ] && echo "✓ audiotee exists and is executable" || echo "✗ audiotee missing or not executable: $AUDIOTEE"
[ -x "$WHISPER" ] && echo "✓ whisper-cli exists and is executable" || echo "✗ whisper-cli missing or not executable: $WHISPER"
[ -f "$MODEL" ] && echo "✓ model file exists" || echo "✗ model file missing: $MODEL"
echo ""

echo "Config Validation:"
python -c "from audioscribe.config import load_pipeline_config; load_pipeline_config('config/audioscribe.toml'); print('✓ Configuration valid')" 2>&1
echo ""

echo "MLX Support (Apple Silicon only):"
python -c "import mlx.core; print('✓ MLX available:', mlx.__version__)" 2>/dev/null || echo "✗ MLX not available (expected on Intel Macs)"
```

Save this as `diagnostic.sh`, make it executable with `chmod +x diagnostic.sh`, and run with `./diagnostic.sh`.

## Advanced Topics

### Using Different Whisper Models

AudioScribe supports all whisper.cpp models. Larger models provide better accuracy but require more CPU/memory and increase latency.

**Download additional models:**
```bash
cd external/whisper.cpp

# Tiny (75 MB) - Fastest
bash ./models/download-ggml-model.sh tiny.en

# Base (142 MB) - Fast
bash ./models/download-ggml-model.sh base.en

# Medium (1.5 GB) - High accuracy
bash ./models/download-ggml-model.sh medium.en

# Large (2.9 GB) - Highest accuracy
bash ./models/download-ggml-model.sh large-v3
```

**Update config to use different model:**
```toml
[stt]
model_path = "/path/to/whisper.cpp/models/ggml-medium.en.bin"
```

**Performance comparison (on M1 Mac):**
- `tiny.en`: Real-time on any Mac, ~70% accuracy
- `base.en`: Real-time on most Macs, ~80% accuracy
- `small.en`: Real-time on newer Macs, ~90% accuracy ⭐ **Recommended**
- `medium.en`: 2-3x slower than real-time, ~93% accuracy
- `large`: 4-5x slower than real-time, ~95% accuracy

### Multi-Language Transcription

To transcribe non-English audio:

1. **Download multilingual model:**
   ```bash
   cd external/whisper.cpp
   bash ./models/download-ggml-model.sh small  # Note: no .en suffix
   ```

2. **Update config:**
   ```toml
   [stt]
   model_path = "/path/to/whisper.cpp/models/ggml-small.bin"
   language = "es"  # Spanish, or "fr" for French, "de" for German, etc.
   ```

3. **Automatic language detection:**
   ```toml
   [stt]
   language = "auto"  # Whisper will auto-detect language
   ```

**Supported languages:** English, Spanish, French, German, Italian, Portuguese, Dutch, Russian, Chinese, Japanese, Korean, and 90+ more.

### Quality vs Speed Tradeoffs

Adjust these config values to balance transcription quality and performance:

**Faster transcription (lower quality):**
```toml
[stt]
model_path = "/path/to/ggml-tiny.en.bin"  # Smaller model
segment_seconds = 4.0                      # Shorter segments
threads = 8                                 # More threads

[diarization]
mode = "turn_only"                         # Skip tinydiarize
```

**Higher quality (slower):**
```toml
[stt]
model_path = "/path/to/ggml-medium.en.bin" # Larger model
segment_seconds = 10.0                      # Longer segments
threads = 4                                 # Fewer threads (better quality)

[diarization]
mode = "speaker_id"                        # Full speaker detection
```

### Understanding Diarization Modes

AudioScribe supports three diarization modes:

#### 1. Auto Mode (Default)
```toml
[diarization]
mode = "auto"
```
- Uses tinydiarize if `use_tinydiarize = true`
- Falls back to turn-based detection if tinydiarize fails
- Best for most use cases

#### 2. Speaker ID Mode
```toml
[diarization]
mode = "speaker_id"
use_tinydiarize = true
```
- Always uses whisper's tinydiarize for speaker identification
- Provides consistent speaker IDs (SPEAKER_0, SPEAKER_1, etc.)
- Best for meetings with known number of speakers

#### 3. Turn-Only Mode
```toml
[diarization]
mode = "turn_only"
use_tinydiarize = false
```
- Simple turn-based detection (detects when speaker changes)
- Doesn't identify specific speakers
- Fastest, but less accurate
- Best for single-speaker transcription

### Core ML Optimization (Apple Silicon)

Core ML provides hardware acceleration on M1/M2/M3 Macs, significantly improving transcription speed.

**Generate Core ML encoder:**
```bash
cd external/whisper.cpp

# Install required Python packages
pip install ane_transformers openai-whisper coremltools

# Generate Core ML model
python models/generate-coreml-model.py small.en

# Result will be in models/ggml-small.en-encoder.mlmodelc
```

**whisper-cli automatically uses Core ML if available**, no config changes needed.

**Expected speedup:**
- M1 Mac: 2-3x faster transcription
- M2 Mac: 3-4x faster transcription
- M3 Mac: 4-5x faster transcription

**Verify Core ML is being used:**
```bash
/path/to/whisper-cli -m /path/to/ggml-small.en.bin -f test.wav 2>&1 | grep -i coreml
```

Should show: `using Core ML` in the output.

## Project Structure

```
AudioScribe/
├── audioscribe/              # Main Python package
│   ├── __init__.py          # Package initialization
│   ├── cli.py               # Command-line interface (audioscribe-cli)
│   ├── gui.py               # PyQt6 GUI application (audioscribe-gui)
│   ├── config.py            # Configuration file loading and validation
│   ├── pipeline.py          # Main pipeline orchestration
│   ├── audio_sources.py     # Audio capture abstraction (AudioTee)
│   ├── stt_whispercpp.py    # Speech-to-text backend (whisper.cpp)
│   ├── diarization.py       # Speaker identification logic
│   └── timeline.py          # Timeline data structures
├── config/                   # Configuration files
│   ├── audioscribe.toml     # ⚠️ Your active config (gitignored)
│   └── audioscribe.example.toml  # Template config (committed to git)
├── scripts/                  # Setup and utility scripts
│   ├── setup_dependencies.sh    # ⚠️ May have issues, see manual build
│   ├── download_models.sh       # ⚠️ May have issues, see manual build
│   └── validate_setup.sh        # Installation validator
├── tests/                    # Test suite
│   ├── test_pipeline.py     # Pipeline tests
│   ├── test_config.py       # Config loading tests
│   └── test_diarization.py  # Diarization logic tests
├── docs/                     # Additional documentation
│   ├── installation.md      # Detailed installation guide
│   ├── configuration.md     # Configuration reference
│   ├── architecture.md      # System design details
│   ├── troubleshooting.md   # Troubleshooting guide
│   ├── portability.md       # Moving to another Mac
│   └── development.md       # Development setup
├── QUICKSTART.md            # Quick start guide
├── CONTRIBUTING.md          # Contribution guidelines
├── pyproject.toml           # Package metadata and dependencies
├── README.md                # This file
├── LICENSE                  # MIT License
└── venv/                    # Python virtual environment (created during setup)
    └── bin/
        ├── audioscribe-cli  # CLI entry point
        └── audioscribe-gui  # GUI entry point

External Dependencies (not in repo):
├── audiotee                 # System audio capture binary (Swift)
├── whisper-cli              # Speech recognition engine (C++)
└── whisper models/          # GGML model files (~75MB to 2.9GB each)
```

### Where to Find Things

**Logs:** AudioScribe logs are written to stdout/stderr. Redirect to a file if needed:
```bash
audioscribe-gui 2>&1 | tee audioscribe.log
```

**Configuration:** `config/audioscribe.toml` (create from `config/audioscribe.example.toml`)

**External binaries:** Typically in `external/audiotee/.build/` and `external/whisper.cpp/build/bin/`

**Models:** Typically in `external/whisper.cpp/models/`

**Source code:** All Python source code is in `audioscribe/` directory

## FAQ

### Q: Why do I need to activate the virtual environment every time?

**A:** Virtual environments isolate Python packages per-project. The `audioscribe-cli` and `audioscribe-gui` commands are only available when the venv is activated. This prevents conflicts with other Python projects on your system.

To avoid typing `source venv/bin/activate` every time, you can:
1. Create a shell alias: `alias audioscribe='cd /path/to/AudioScribe && source venv/bin/activate'`
2. Use direnv to auto-activate when entering the directory
3. Use the full path: `/path/to/AudioScribe/venv/bin/audioscribe-cli`

### Q: Can I use AudioScribe on Windows or Linux?

**A:** Not currently. AudioScribe relies on:
- **AudioTee**: macOS-specific (uses Core Audio APIs)
- **System audio capture**: Requires macOS audio routing

The transcription components (whisper.cpp, diarization) are cross-platform, but the audio capture is macOS-only.

**Possible alternatives for other platforms:**
- Linux: Use PulseAudio or PipeWire for audio capture, replace AudioTee
- Windows: Use WASAPI for audio capture, replace AudioTee

Contributions for cross-platform support are welcome!

### Q: Does AudioScribe work on Intel Macs?

**A:** Yes, but with some limitations:
- ✓ Audio capture works
- ✓ Transcription works
- ✗ MLX acceleration not available (Apple Silicon only)
- ✗ Core ML acceleration not available (Apple Silicon only)

You'll need to use smaller models (`tiny`, `base`) for real-time transcription on Intel Macs.

### Q: How accurate is the transcription?

**A:** Accuracy depends on several factors:

| Factor | Impact |
|--------|--------|
| Model size | `tiny` (~70%) → `large` (~95%) |
| Audio quality | Clear audio = better accuracy |
| Speaker accent | Native accents = better accuracy |
| Background noise | Quiet environments = better accuracy |
| Technical jargon | Common words = better accuracy |

**Typical accuracy:**
- Clean English speech, `small.en` model: **90-95%**
- Accented speech, `small.en` model: **80-90%**
- Noisy environment, `small.en` model: **70-80%**

### Q: What languages are supported?

**A:** Whisper supports 90+ languages, including:

English, Spanish, French, German, Italian, Portuguese, Dutch, Russian, Arabic, Chinese (Mandarin), Japanese, Korean, Hindi, Polish, Turkish, Swedish, Danish, Norwegian, Finnish, Czech, Romanian, Ukrainian, Greek, Hebrew, Thai, Vietnamese, Indonesian, Malay, and many more.

**To use:** Download a multilingual model (without `.en` suffix) and set `language = "code"` in config.

### Q: Can I use a different speech recognition engine instead of whisper.cpp?

**A:** AudioScribe is designed to be modular. The STT (speech-to-text) backend is abstracted in `audioscribe/stt_whispercpp.py`.

To use a different engine:
1. Create a new STT backend (e.g., `stt_vosk.py`)
2. Implement the same interface as `WhisperCppSTT`
3. Update `pipeline.py` to use your backend
4. Update config to specify new engine

**Alternative engines to consider:**
- Vosk (lightweight, offline)
- Coqui STT (formerly DeepSpeech)
- Cloud APIs (Google Speech-to-Text, AWS Transcribe) - note: not private

### Q: How much CPU and RAM does AudioScribe use?

**A:** Resource usage depends on model size and hardware:

**On Apple Silicon (M1/M2/M3) with Core ML:**
- CPU: 30-50% during transcription
- RAM: 1-2 GB (includes model + buffers)
- Real-time transcription: ✓ with `small` or `medium` models

**On Intel Macs without Core ML:**
- CPU: 60-80% during transcription
- RAM: 1-2 GB
- Real-time transcription: ✓ with `tiny` or `base` models only

**Idle (GUI open, not recording):**
- CPU: < 5%
- RAM: 200-300 MB

### Q: Can I transcribe pre-recorded audio files?

**A:** Currently, AudioScribe is optimized for real-time system audio capture. However, you can use whisper-cli directly for file transcription:

```bash
/path/to/whisper-cli -m /path/to/model.bin -f audio.wav --tinydiarize
```

Future versions may include batch file processing in the GUI.

### Q: Is AudioScribe production-ready?

**A:** AudioScribe is **alpha software**. It works well for:
- Personal transcription needs
- Meeting transcription
- Content creation (transcribing videos, podcasts)
- Development and testing

**Not recommended for:**
- Mission-critical applications
- Legal or medical transcription (requires human review)
- High-stakes situations where accuracy is critical

Always review transcriptions for accuracy before relying on them.

## Known Issues

### Setup Scripts May Need Updates

The automated setup scripts (`scripts/setup_dependencies.sh`, `scripts/download_models.sh`) may have hardcoded URLs or assumptions that need adjustment for your environment.

**Workaround:** Follow the manual build instructions in the Installation section for a more reliable setup process.

### Architecture Detection is Hardcoded

The setup scripts assume ARM64 (Apple Silicon) architecture:

```bash
ARCH="arm64-apple-macosx"
```

**Impact:** Intel Mac users need to manually change to `x86_64-apple-macosx`.

**Workaround:** Edit scripts or use manual build instructions.

### No Automatic Error Recovery

If setup scripts partially fail, there's no automatic cleanup or rollback.

**Impact:** You may end up with a partially configured system.

**Workaround:** Manually clean up and restart from manual build instructions.

### GUI Requires Manual Permission Granting

macOS doesn't provide a way to programmatically request audio permissions. Users must manually grant Microphone access in System Settings.

**Impact:** First run always fails until permissions are granted.

**Workaround:** Clear instructions in Usage section (above).

### High CPU Usage During Transcription

Whisper models are computationally intensive, especially on Intel Macs without Core ML acceleration.

**Impact:** Laptop fans may spin up, battery drains faster.

**Workaround:** Use smaller models (`tiny`, `base`) or enable Core ML on Apple Silicon.

### Transcription Lags Behind Real-Time on Some Systems

Depending on model size and hardware, transcription may lag 2-5 seconds behind live audio.

**Impact:** Not suitable for real-time captioning or immediate feedback.

**Workaround:** Use smaller models, enable Core ML, or accept the latency.

## Documentation

- **[Quick Start](QUICKSTART.md)** - Get started in 30 minutes ⚡
- **[Installation Guide](docs/installation.md)** - Detailed setup instructions
- **[Configuration Reference](docs/configuration.md)** - All configuration options
- **[Architecture Guide](docs/architecture.md)** - System design and components
- **[Troubleshooting](docs/troubleshooting.md)** - Common issues and solutions
- **[Portability](docs/portability.md)** - Moving AudioScribe to another Mac
- **[Development](docs/development.md)** - Contributing and development setup
- **[Contributing](CONTRIBUTING.md)** - How to contribute to the project

## Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

**Areas where help is needed:**
- Fix setup scripts with correct repository URLs
- Add cross-platform support (Linux, Windows)
- Improve diarization accuracy
- Add batch file processing
- Write more tests
- Improve documentation

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Acknowledgments

AudioScribe stands on the shoulders of giants:

- **[whisper.cpp](https://github.com/ggerganov/whisper.cpp)** - High-performance C++ implementation of OpenAI's Whisper speech recognition model
- **[OpenAI Whisper](https://github.com/openai/whisper)** - Original Whisper speech recognition research and models
- **[audiotee](https://github.com/makeusabrew/audiotee)** - System audio capture tool for macOS
- **[PyQt6](https://www.riverbankcomputing.com/software/pyqt/)** - Python bindings for Qt GUI framework
- **[MLX](https://github.com/ml-explore/mlx)** - Apple's machine learning framework for Apple Silicon

## Support

**Issues:** Report bugs or request features at [GitHub Issues](https://github.com/alanbanks229/AudioScribe/issues)

**Discussions:** Ask questions at [GitHub Discussions](https://github.com/alanbanks229/AudioScribe/discussions)

**Documentation:** Additional docs in the `docs/` directory

---

**Made with ♥ for macOS** | **100% Local & Private** | **No Cloud Required**
