# AudioScribe Troubleshooting Guide

This guide helps resolve common issues with AudioScribe.

## Quick Diagnostic Flow

**Start here:**
1. Can't run `audioscribe-cli --help` → [Virtual Environment Issues](#virtual-environment-issues)
2. CLI works but no audio captured → [No Audio Captured](#no-audio-captured-silent)
3. Audio captured but no transcription → [No Transcription Output](#no-transcription-output)
4. Transcription works but wrong results → [Transcription Errors/Garbled](#transcription-errorsgarbled)
5. Other issues → Search this page or [open an issue](https://github.com/alanbanks229/AudioScribe/issues)

## Common First-Run Issues

### Command Not Found: audioscribe-cli

**Cause:** Virtual environment not activated

**Fix:**
```bash
cd /path/to/AudioScribe
source venv/bin/activate
```

**Verify:**
```bash
which audioscribe-cli
# Should show: /path/to/AudioScribe/venv/bin/audioscribe-cli
```

### No Audio Captured (0 samples)

**Cause:** Missing required macOS permissions

**Fix:** Grant BOTH permissions:
1. **System Settings** → **Privacy & Security** → **Screen Recording** → Enable Terminal
2. **System Settings** → **Privacy & Security** → **Microphone** → Enable Terminal
3. **Restart terminal** after granting both permissions
4. Play some audio and test again

### Config File Not Found

**Cause:** config/audioscribe.toml doesn't exist

**Fix:**
```bash
cp config/audioscribe.example.toml config/audioscribe.toml
# Edit with your actual paths
nano config/audioscribe.toml
```

### Binary Not Found

**Cause:** Incorrect paths in config or binaries not built

**Fix:**
```bash
# Verify binaries exist
ls -la external/audiotee/.build/arm64-apple-macosx/release/audiotee
ls -la external/whisper.cpp/build/bin/whisper-cli

# If missing, rebuild
./scripts/setup_dependencies.sh
```

### Model File Not Found

**Cause:** Whisper model not downloaded

**Fix:**
```bash
./scripts/download_models.sh
# Or manually:
cd external/whisper.cpp
bash ./models/download-ggml-model.sh small.en
```

## Quick Diagnostics

Run these commands to quickly identify problems:

```bash
# 1. Check setup
./scripts/validate_setup.sh

# 2. Test audio capture
python scripts/test_audio.py

# 3. Check configuration
cat config/audioscribe.toml
```

## Installation Issues

### Xcode Command Line Tools Missing

**Symptom:**
```
error: unable to locate Xcode
swift: command not found
make: command not found
```

**Solution:**
```bash
xcode-select --install
```

Wait for installation to complete, then retry setup.

### Python Version Too Old

**Symptom:**
```
Python version too old
Syntax errors in code
```

**Solution:**
Install Python 3.11+:
```bash
# Via Homebrew
brew install python@3.11

# Or download from python.org
```

Then recreate virtual environment:
```bash
rm -rf venv
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Setup Script Fails

**Symptom:**
```
./scripts/setup_dependencies.sh: Permission denied
```

**Solution:**
```bash
chmod +x scripts/*.sh
./scripts/setup_dependencies.sh
```

**Symptom:**
```
git clone failed: repository not found
```

**Solution:**
The audiotee repository is at https://github.com/makeusabrew/audiotee. If needed, update `scripts/setup_dependencies.sh` to match your fork location.

### Build Failures

**Symptom:**
```
audiotee build failed
whisper.cpp build failed
```

**Check:**
1. Xcode Command Line Tools installed
2. Sufficient disk space (~2GB)
3. Internet connection for git clone
4. Architecture (Apple Silicon vs Intel)

**Solution:**
```bash
# Clean and rebuild
rm -rf external/
./scripts/setup_dependencies.sh
```

## Audio Capture Issues

### No Audio Captured (Silent)

**Symptom:**
```
All chunks show rms=0.0000
Timeline shows no activity
```

**Solution 1: Grant Required Permissions**

AudioScribe requires **BOTH** permissions:
1. **System Settings** → **Privacy & Security** → **Screen Recording** → Enable Terminal
2. **System Settings** → **Privacy & Security** → **Microphone** → Enable Terminal
3. **Restart Terminal** (important!)
4. Test again: `python scripts/test_audio.py`

**Solution 2: Audio Not Playing**
- Ensure audio is actually playing during capture
- Try playing music, videos, or system sounds
- Check system volume is not muted

**Solution 3: Wrong Audio Device**
- AudioTee captures default output device
- Change default device in System Settings → Sound
- Restart AudioScribe

### Permission Denied Error

**Symptom:**
```
AudioTee: Failed to create audio tap
AudioTee: Permission denied
```

**Solution:**
Grant **BOTH** Screen Recording and Microphone permissions:
1. **System Settings** → **Privacy & Security** → **Screen Recording** → Enable Terminal
2. **System Settings** → **Privacy & Security** → **Microphone** → Enable Terminal
3. Restart terminal after granting permissions

### AudioTee Crashes

**Symptom:**
```
audiotee process terminated unexpectedly
Broken pipe error
```

**Check:**
```bash
# Test AudioTee directly
/path/to/audiotee --sample-rate 16000 --chunk-duration 0.2 > /dev/null
```

**Solution:**
1. Verify AudioTee binary exists and is executable
2. Check for macOS version compatibility
3. Rebuild AudioTee: `./scripts/setup_dependencies.sh`

### Low Audio Levels

**Symptom:**
```
RMS values very low (< 0.01)
Transcription misses words
```

**Solution:**
1. Increase system volume
2. Play audio closer to microphone (if using mic input)
3. Check AudioTee is capturing correct device
4. Verify no system-wide volume limiters

## Transcription Issues

### No Transcription Output

**Symptom:**
```
Pipeline runs but no transcript appears
Empty JSON segments
```

**Check configuration:**
```bash
# Verify model path
ls -lh /path/to/ggml-small.en.bin

# Verify whisper binary
/path/to/whisper-cli --help
```

**Solution 1: Model Not Found**
```bash
./scripts/download_models.sh
```

**Solution 2: Wrong Model Path**
Edit `config/audioscribe.toml`:
```toml
[stt]
model_path = "/correct/path/to/model.bin"
```

**Solution 3: No Speech Detected**
- Ensure audio contains speech (not just music/noise)
- Speak clearly during test
- Check audio capture is working first

### Transcription Errors/Garbled

**Symptom:**
```
Text is nonsensical or wrong
Many [BLANK] segments
Low accuracy
```

**Solution 1: Use Better Model**
```bash
cd external/whisper.cpp/models
./download-ggml-model.sh medium.en
```

Update config:
```toml
[stt]
model_path = "/path/to/ggml-medium.en.bin"
```

**Solution 2: Adjust Segment Duration**
```toml
[stt]
segment_seconds = 10.0  # Longer segments for better context
```

**Solution 3: Check Audio Quality**
- Ensure clear audio (reduce background noise)
- Verify sample rate is 16000 Hz
- Check for audio capture issues first

### Transcription Too Slow

**Symptom:**
```
Long delays between speech and text
High CPU usage
```

**Solution 1: Use Faster Model**
```toml
[stt]
model_path = "/path/to/ggml-tiny.en.bin"  # Faster, less accurate
```

**Solution 2: Reduce Threads**
```toml
[stt]
threads = 2  # Lower CPU usage
```

**Solution 3: Shorter Segments**
```toml
[stt]
segment_seconds = 4.0  # More responsive
```

**Solution 4: Check Core ML**
Verify Core ML encoder exists:
```bash
ls -ld external/whisper.cpp/models/ggml-small.en-encoder.mlmodelc/
```

If missing:
```bash
cd external/whisper.cpp/models
./generate-coreml-model.sh small.en
```

### Wrong Language Detected

**Symptom:**
```
Transcription is in wrong language
Mixed language output
```

**Solution:**
Specify language explicitly:
```toml
[stt]
language = "en"  # Force English
```

Use English-only model:
```toml
[stt]
model_path = "/path/to/ggml-small.en.bin"  # .en models are English-only
```

## Diarization Issues

### All Speakers Labeled Same

**Symptom:**
```
All segments show "Speaker_0"
No speaker changes detected
```

**Solution 1: Enable tinydiarize**
```toml
[stt]
use_tinydiarize = true

[diarization]
mode = "auto"
```

**Solution 2: Increase max_speakers**
```toml
[diarization]
max_speakers = 3  # Or higher
```

**Solution 3: Ensure Multiple Speakers**
- Test with clear multi-speaker audio
- Speakers should have distinct voices
- Avoid overlapping speech

### Speaker IDs Inconsistent

**Symptom:**
```
Same speaker gets different IDs
Speaker IDs change mid-conversation
```

**Explanation:**
Whisper tinydiarize detects speakers per-segment, not globally. This is a known limitation.

**Workaround:**
- Use longer segment_seconds for consistency
- Post-process to merge speakers
- Accept some inconsistency (inherent to model)

### Tinydiarize Not Working

**Symptom:**
```
use_tinydiarize = true but no speaker IDs
Falls back to turn-based mode
```

**Solution:**
Check whisper.cpp supports tinydiarize:
```bash
/path/to/whisper-cli --help | grep tinydiarize
```

If not found, rebuild whisper.cpp:
```bash
cd external/whisper.cpp
git pull  # Get latest version
WHISPER_COREML=1 make
```

## GUI Issues

### GUI Won't Start

**Symptom:**
```
ModuleNotFoundError: No module named 'PyQt6'
```

**Solution:**
```bash
source venv/bin/activate
pip install PyQt6
```

### GUI Freezes

**Symptom:**
- Window becomes unresponsive
- Can't click buttons

**Solution:**
- Click "Stop" button (may need to wait)
- Force quit if necessary (⌘Q)
- Check terminal for error messages
- Reduce load (smaller model, fewer threads)

### Timeline Not Updating

**Symptom:**
- GUI starts but timeline stays empty
- Transcript pane empty

**Cause:**
Pipeline may not be emitting events.

**Check:**
```bash
# Test pipeline directly
audioscribe-cli --config config/audioscribe.toml test-pipeline --duration 30
```

If CLI works but GUI doesn't, report as bug.

### Timeline Display Glitches

**Symptom:**
- Overlapping segments
- Wrong colors
- Misaligned labels

**Solution:**
1. Click "Clear" button
2. Restart GUI
3. Check display scaling (System Settings)

## Configuration Issues

### Config File Not Found

**Symptom:**
```
FileNotFoundError: config/audioscribe.toml
```

**Solution:**
```bash
# Create from example
cp config/audioscribe.example.toml config/audioscribe.toml

# Or run setup
./scripts/setup_dependencies.sh
```

### Invalid Configuration

**Symptom:**
```
KeyError: 'whisper_bin'
ValueError: Invalid sample_rate
```

**Solution:**
Compare with example config:
```bash
diff config/audioscribe.toml config/audioscribe.example.toml
```

Restore from example if needed:
```bash
cp config/audioscribe.example.toml config/audioscribe.toml
./scripts/setup_dependencies.sh  # Regenerate paths
```

### Paths Don't Exist

**Symptom:**
```
FileNotFoundError: /Users/olduser/...
```

**Solution:**
Update paths in `config/audioscribe.toml` or run:
```bash
./scripts/setup_dependencies.sh
```

## Import Errors

### Module Not Found

**Symptom:**
```
ModuleNotFoundError: No module named 'audioscribe'
```

**Solution:**
Ensure running from project root:
```bash
cd /path/to/AudioScribe
audioscribe-gui
```

**Symptom:**
```
ModuleNotFoundError: No module named 'numpy'
```

**Solution:**
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Import audioscribe Fails

**Symptom:**
```
ImportError: cannot import name 'load_pipeline_config'
```

**Solution:**
Check package structure:
```bash
ls -la audioscribe/
# Should have: config.py, pipeline.py, etc.
```

If `utterr_macos/` exists instead:
```bash
mv utterr_macos audioscribe
```

## Performance Issues

### High CPU Usage

**Cause:**
Whisper.cpp is compute-intensive during transcription.

**Solutions:**
1. Use smaller model (tiny.en or base.en)
2. Reduce threads:
   ```toml
   [stt]
   threads = 2
   ```
3. Increase segment_seconds (less frequent processing)

### High Memory Usage

**Cause:**
Large whisper model loaded in memory.

**Solutions:**
1. Use smaller model
2. Close other applications
3. Increase system RAM (if possible)

### System Lag

**Cause:**
AudioScribe consuming too many resources.

**Solutions:**
1. Reduce threads
2. Use smaller model
3. Close GUI during testing (use CLI instead)

## Debugging Tips

### Enable Verbose Logging

```bash
audioscribe-cli --verbose --config config/audioscribe.toml test-pipeline --duration 30
```

### Check Process Status

```bash
# While AudioScribe is running
ps aux | grep audiotee
ps aux | grep whisper-cli
```

### Monitor Resource Usage

```bash
# In another terminal
top -pid $(pgrep -f "audioscribe-gui")
```

### Test Components Individually

```bash
# Test audio only
audioscribe-cli --config config/audioscribe.toml test-audio-capture --duration 10

# Test transcription only
audioscribe-cli --config config/audioscribe.toml test-transcription --duration 30

# Test full pipeline
audioscribe-cli --config config/audioscribe.toml test-pipeline --duration 30
```

### Check Logs

```bash
# Terminal output shows all errors
# Look for lines with "ERROR" or "WARNING"
```

## Getting Help

### Collect Diagnostic Info

Before reporting issues, collect:

1. **System info:**
   ```bash
   sw_vers
   python3 --version
   ```

2. **AudioScribe version:**
   ```bash
   cat audioscribe/__init__.py | grep version
   ```

3. **Configuration:**
   ```bash
   cat config/audioscribe.toml
   # Redact any sensitive paths if sharing publicly
   ```

4. **Error messages:**
   Copy full error output from terminal

5. **Test results:**
   ```bash
   ./scripts/validate_setup.sh > diagnostic.log 2>&1
   ```

### Report Issues

Open issue at: https://github.com/alanbanks229/AudioScribe/issues

Include:
- System info
- Error messages
- Steps to reproduce
- What you've tried

### Community Support

- Check existing issues for solutions
- Search documentation
- Review configuration examples

## Common Error Messages

### "Screen Recording permission required"

**Fix:** Grant permission in System Settings → Privacy & Security → Screen Recording

### "Model not found"

**Fix:** Run `./scripts/download_models.sh`

### "audiotee: command not found"

**Fix:** Run `./scripts/setup_dependencies.sh`

### "whisper-cli: command not found"

**Fix:** Run `./scripts/setup_dependencies.sh`

### "No module named 'PyQt6'"

**Fix:** `pip install PyQt6` (in virtual environment)

### "Permission denied" (shell script)

**Fix:** `chmod +x scripts/*.sh`

### "Virtual environment not activated"

**Fix:** `source venv/bin/activate`

## Still Having Issues?

1. Try clean reinstall:
   ```bash
   cd /path/to/AudioScribe
   rm -rf venv/ external/
   ./scripts/setup_dependencies.sh
   ./scripts/download_models.sh
   ./scripts/validate_setup.sh
   ```

2. Check system requirements:
   - macOS 15.0 or later
   - Python 3.11+
   - Xcode Command Line Tools
   - ~2GB free disk space

3. Report bug with diagnostic info (see above)
