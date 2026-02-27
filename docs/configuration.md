# AudioScribe Configuration Guide

This guide explains all configuration options available in `config/audioscribe.toml`.

## Configuration File Location

The main configuration file is located at:
```
config/audioscribe.toml
```

An example configuration with comments is available at:
```
config/audioscribe.example.toml
```

## Configuration Format

AudioScribe uses TOML format, organized into three main sections:

1. **[audio]** - Audio capture settings
2. **[stt]** - Speech-to-text settings
3. **[diarization]** - Speaker diarization settings

## [audio] Section

Controls audio capture via AudioTee.

### source
- **Type:** String
- **Default:** `"audiotee"`
- **Description:** Audio source backend (currently only "audiotee" is supported)

```toml
source = "audiotee"
```

### audiotee_bin
- **Type:** String (path)
- **Default:** Auto-detected by setup script
- **Description:** Full path to the audiotee binary

```toml
audiotee_bin = "/path/to/external/audiotee/.build/arm64-apple-macosx/release/audiotee"
```

**Note:** This is automatically set by `scripts/setup_dependencies.sh`

### sample_rate
- **Type:** Integer
- **Default:** `16000`
- **Range:** 8000-48000
- **Description:** Audio sample rate in Hz

```toml
sample_rate = 16000  # 16kHz (recommended for speech)
```

**Common values:**
- `8000` - Telephone quality (minimal, not recommended)
- `16000` - Standard for speech recognition (recommended)
- `22050` - CD quality half rate
- `44100` - CD quality (unnecessary for speech, larger files)

### channels
- **Type:** Integer
- **Default:** `1`
- **Description:** Number of audio channels (1 = mono, 2 = stereo)

```toml
channels = 1  # Mono (recommended for speech)
```

**Note:** Speech recognition works best with mono audio. Stereo provides no benefit for transcription.

### chunk_samples
- **Type:** Integer
- **Default:** `2048`
- **Description:** Number of samples per read chunk

```toml
chunk_samples = 2048
```

**Calculation:** With 16kHz sample rate:
- 2048 samples = 0.128 seconds (128ms)
- Smaller = more responsive, higher CPU overhead
- Larger = less responsive, lower CPU overhead

### chunk_duration
- **Type:** Float
- **Default:** `0.2`
- **Description:** Duration of each audio chunk in seconds

```toml
chunk_duration = 0.2  # 200 milliseconds
```

This controls AudioTee's internal buffering. Smaller values reduce latency but increase overhead.

### mute
- **Type:** Boolean
- **Default:** `false`
- **Description:** Mute system audio during capture

```toml
mute = false  # Don't mute (normal operation)
```

**Note:** Setting to `true` will silence your system audio while AudioScribe is running.

## [stt] Section

Controls speech-to-text processing via whisper.cpp.

### engine
- **Type:** String
- **Default:** `"whisper_cpp"`
- **Description:** Speech-to-text engine (currently only "whisper_cpp" is supported)

```toml
engine = "whisper_cpp"
```

### whisper_bin
- **Type:** String (path)
- **Default:** Auto-detected by setup script
- **Description:** Full path to whisper-cli binary

```toml
whisper_bin = "/path/to/external/whisper.cpp/build/bin/whisper-cli"
```

**Note:** This is automatically set by `scripts/setup_dependencies.sh`

### model_path
- **Type:** String (path)
- **Default:** Auto-detected by setup script
- **Description:** Full path to GGML whisper model file

```toml
model_path = "/path/to/external/whisper.cpp/models/ggml-small.en.bin"
```

**Available models:**
- `tiny.en` - 75MB, fastest, lowest accuracy
- `base.en` - 142MB, fast, moderate accuracy
- `small.en` - 466MB, balanced (recommended)
- `medium.en` - 1.5GB, slower, high accuracy
- `large` - 3GB, slowest, highest accuracy

**Note:**
- `.en` models are English-only (faster)
- Non-`.en` models support multiple languages (slower)
- This is automatically set by `scripts/download_models.sh`

### language
- **Type:** String
- **Default:** `"en"`
- **Description:** Language code for transcription

```toml
language = "en"  # English
```

**Common languages:**
- `en` - English
- `es` - Spanish
- `fr` - French
- `de` - German
- `it` - Italian
- `pt` - Portuguese
- `ja` - Japanese
- `zh` - Chinese

**Note:** Requires non-`.en` model for non-English languages.

### segment_seconds
- **Type:** Float
- **Default:** `8.0`
- **Range:** 1.0-30.0
- **Description:** Duration of each transcription segment in seconds

```toml
segment_seconds = 8.0  # 8 second segments
```

**Tuning:**
- Smaller (2-4s) - More responsive, may cut off words
- Larger (10-15s) - Better context, higher latency
- 8 seconds is a good balance for real-time use

### threads
- **Type:** Integer
- **Default:** `4`
- **Description:** Number of CPU threads for whisper processing

```toml
threads = 4
```

**Tuning:**
- Fewer threads - Lower CPU usage, slower processing
- More threads - Higher CPU usage, faster processing
- Recommended: Number of performance cores on your Mac

**Apple Silicon guidelines:**
- M1/M2 base: 4 threads
- M1/M2 Pro: 6-8 threads
- M1/M2 Max: 8-10 threads

### use_tinydiarize
- **Type:** Boolean
- **Default:** `true`
- **Description:** Enable whisper's built-in tinydiarize mode for speaker detection

```toml
use_tinydiarize = true
```

**When enabled:**
- Whisper attempts to identify different speakers
- Provides speaker IDs in transcription output
- More accurate than turn-based detection

**When disabled:**
- Falls back to turn-based speaker detection
- Simpler, but less accurate

## [diarization] Section

Controls speaker identification and diarization.

### mode
- **Type:** String
- **Default:** `"auto"`
- **Options:** `"auto"`, `"speaker_id"`, `"turn_only"`
- **Description:** Diarization strategy

```toml
mode = "auto"
```

**Modes:**
- `auto` - Use tinydiarize if enabled, otherwise turn-based
- `speaker_id` - Always use tinydiarize for speaker IDs
- `turn_only` - Simple turn-based speaker detection (no tinydiarize)

**Recommendations:**
- Use `auto` for best results
- Use `speaker_id` if you always want speaker IDs
- Use `turn_only` for debugging or when tinydiarize fails

### hidden_fallback
- **Type:** Boolean
- **Default:** `true`
- **Description:** Fall back to hidden speaker IDs if tinydiarize fails

```toml
hidden_fallback = true
```

**When enabled:**
- If tinydiarize fails, uses hidden turn-based IDs
- Ensures pipeline continues even if speaker detection fails

**When disabled:**
- Pipeline fails if tinydiarize encounters errors
- Useful for debugging tinydiarize issues

### max_speakers
- **Type:** Integer
- **Default:** `2`
- **Range:** 1-10
- **Description:** Maximum number of speakers to detect

```toml
max_speakers = 2
```

**Tuning:**
- Set to expected number of speakers
- Higher values allow more speakers but may cause false splits
- Lower values merge speakers together if exceeded

## Example Configurations

### High Accuracy (Slower)

```toml
[audio]
source = "audiotee"
audiotee_bin = "/path/to/audiotee"
sample_rate = 16000
channels = 1
chunk_samples = 4096
chunk_duration = 0.5
mute = false

[stt]
engine = "whisper_cpp"
whisper_bin = "/path/to/whisper-cli"
model_path = "/path/to/ggml-medium.en.bin"
language = "en"
segment_seconds = 12.0
threads = 8
use_tinydiarize = true

[diarization]
mode = "speaker_id"
hidden_fallback = true
max_speakers = 3
```

### Low Latency (Faster)

```toml
[audio]
source = "audiotee"
audiotee_bin = "/path/to/audiotee"
sample_rate = 16000
channels = 1
chunk_samples = 1024
chunk_duration = 0.1
mute = false

[stt]
engine = "whisper_cpp"
whisper_bin = "/path/to/whisper-cli"
model_path = "/path/to/ggml-tiny.en.bin"
language = "en"
segment_seconds = 4.0
threads = 4
use_tinydiarize = false

[diarization]
mode = "turn_only"
hidden_fallback = true
max_speakers = 2
```

### Non-English Configuration

```toml
[audio]
source = "audiotee"
audiotee_bin = "/path/to/audiotee"
sample_rate = 16000
channels = 1
chunk_samples = 2048
chunk_duration = 0.2
mute = false

[stt]
engine = "whisper_cpp"
whisper_bin = "/path/to/whisper-cli"
model_path = "/path/to/ggml-small.bin"  # Note: NOT .en model
language = "es"  # Spanish
segment_seconds = 8.0
threads = 4
use_tinydiarize = true

[diarization]
mode = "auto"
hidden_fallback = true
max_speakers = 2
```

## Environment-Specific Paths

Paths in the configuration are absolute. Common locations:

**Setup script locations:**
```toml
audiotee_bin = "/Users/yourusername/Documents/AudioScribe/external/audiotee/.build/arm64-apple-macosx/release/audiotee"
whisper_bin = "/Users/yourusername/Documents/AudioScribe/external/whisper.cpp/build/bin/whisper-cli"
model_path = "/Users/yourusername/Documents/AudioScribe/external/whisper.cpp/models/ggml-small.en.bin"
```

**Manual installation locations:**
```toml
audiotee_bin = "/usr/local/bin/audiotee"
whisper_bin = "/opt/homebrew/bin/whisper-cli"
model_path = "/Users/yourusername/.whisper/models/ggml-small.en.bin"
```

## Testing Configuration Changes

After modifying configuration, test with CLI:

```bash
# Test audio capture
audioscribe-cli --config config/audioscribe.toml probe-audiotee --duration 10

# Test transcription
audioscribe-cli --config config/audioscribe.toml transcribe-live --duration 30

# Test full pipeline
audioscribe-cli --config config/audioscribe.toml run-pipeline --duration 30
```

## Configuration Validation

The configuration is validated at runtime. Common errors:

**File not found:**
```
FileNotFoundError: /path/to/audiotee not found
```
**Solution:** Check paths, run `scripts/setup_dependencies.sh`

**Invalid value:**
```
ValueError: sample_rate must be between 8000 and 48000
```
**Solution:** Check parameter ranges in this guide

**Missing required field:**
```
KeyError: 'whisper_bin' not found in [stt] section
```
**Solution:** Compare with `config/audioscribe.example.toml`

## Advanced Topics

### Command-Line Overrides

You can override configuration values via command-line:

```bash
audioscribe-cli \
  --config config/audioscribe.toml \
  --language es \
  --segment-seconds 10.0 \
  --threads 8 \
  run-pipeline --duration 60
```

See `audioscribe-cli --help` for all options.

### Multiple Configurations

Create different configuration files for different scenarios:

```bash
config/
├── audioscribe.toml           # Default
├── audioscribe-highquality.toml
├── audioscribe-lowlatency.toml
└── audioscribe-spanish.toml
```

Use with:
```bash
audioscribe-gui --config config/audioscribe-highquality.toml
```

## Next Steps

- See [Troubleshooting Guide](troubleshooting.md) for common issues
- See [Architecture Guide](architecture.md) to understand the system
- See [Installation Guide](installation.md) for setup details
