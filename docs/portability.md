# AudioScribe Portability Guide

This guide explains how to move AudioScribe to another Mac while maintaining full functionality.

## Overview

AudioScribe is designed to be portable across macOS machines. The project is self-contained, with all dependencies either in the virtual environment or the `external/` directory.

## Quick Transfer (Recommended)

### On Original Mac

```bash
cd ~/Documents
tar -czf audioscribe-portable.tar.gz AudioScribe
```

Transfer `audioscribe-portable.tar.gz` to the new Mac (USB, AirDrop, network, etc.)

### On New Mac

```bash
cd ~/Documents
tar -xzf audioscribe-portable.tar.gz
cd AudioScribe

# Rebuild dependencies for the new machine
./scripts/setup_dependencies.sh

# Validate installation
./scripts/validate_setup.sh
```

## What Gets Preserved

When transferring AudioScribe, these components are preserved:

✅ **Preserved automatically:**
- Python source code (`audioscribe/`, `apps/`, `scripts/`)
- Configuration files (`config/audioscribe.toml`)
- Documentation (`docs/`, `README.md`)
- Project structure

✅ **Preserved if transferred:**
- Whisper models (`external/whisper.cpp/models/*.bin`, `*.mlmodelc/`)
- External source code (`external/audiotee/`, `external/whisper.cpp/`)

❌ **Must be rebuilt:**
- Compiled binaries (architecture-specific)
- Virtual environment (Python version may differ)

## Transfer Methods

### Method 1: Full Directory Copy (Fastest)

**Pros:**
- Preserves everything including models
- No re-downloading (saves bandwidth)
- Fastest if you have fast local transfer

**Steps:**
```bash
# On original Mac
cd ~/Documents
tar -czf audioscribe-full.tar.gz AudioScribe

# Transfer file to new Mac

# On new Mac
cd ~/Documents
tar -xzf audioscribe-full.tar.gz
cd AudioScribe
./scripts/setup_dependencies.sh  # Rebuild binaries
./scripts/validate_setup.sh      # Test everything
```

### Method 2: Git Clone (Clean Start)

**Pros:**
- Always gets latest version
- No cruft from old installation
- Best for version control workflow

**Steps:**
```bash
# On new Mac
git clone https://github.com/alanbanks229/AudioScribe.git
cd AudioScribe
./scripts/setup_dependencies.sh  # Build everything
./scripts/download_models.sh     # Download models
./scripts/validate_setup.sh      # Test everything
```

### Method 3: Minimal Transfer (Bandwidth-Efficient)

**Pros:**
- Small transfer size
- Good for remote/cloud transfers

**Steps:**
```bash
# On original Mac - exclude large files
cd ~/Documents
tar -czf audioscribe-minimal.tar.gz \
    --exclude='AudioScribe/external' \
    --exclude='AudioScribe/venv' \
    --exclude='AudioScribe/__pycache__' \
    AudioScribe

# Transfer to new Mac

# On new Mac
cd ~/Documents
tar -xzf audioscribe-minimal.tar.gz
cd AudioScribe
./scripts/setup_dependencies.sh  # Build + download everything
./scripts/download_models.sh
./scripts/validate_setup.sh
```

## Transferring Models Separately

Whisper models are large (~1GB with Core ML). If you want to avoid re-downloading:

### Export Models

```bash
# On original Mac
cd AudioScribe/external/whisper.cpp/models
tar -czf whisper-models.tar.gz ggml-*.bin ggml-*.mlmodelc
```

### Import Models

```bash
# On new Mac (after running setup_dependencies.sh)
cd AudioScribe/external/whisper.cpp/models
tar -xzf /path/to/whisper-models.tar.gz

# Update config to use transferred models
# (setup_dependencies.sh will have already set correct paths)
```

## Configuration Updates

After transfer, the setup script automatically updates paths in `config/audioscribe.toml`.

If you need to manually update paths:

```toml
[audio]
audiotee_bin = "/Users/yourname/Documents/AudioScribe/external/audiotee/.build/arm64-apple-macosx/release/audiotee"

[stt]
whisper_bin = "/Users/yourname/Documents/AudioScribe/external/whisper.cpp/build/bin/whisper-cli"
model_path = "/Users/yourname/Documents/AudioScribe/external/whisper.cpp/models/ggml-small.en.bin"
```

## Different Installation Locations

If you install AudioScribe in a different location on the new Mac:

```bash
# Example: Install to /Applications instead of ~/Documents
cd /Applications
tar -xzf audioscribe-portable.tar.gz
cd AudioScribe

# Run setup (automatically updates paths)
./scripts/setup_dependencies.sh
./scripts/validate_setup.sh
```

All paths are automatically adjusted based on the project root location.

## Virtual Environment Considerations

**Don't transfer the virtual environment** - it's machine and Python-version specific.

The setup process will:
1. Create a new virtual environment
2. Install compatible Python packages
3. Ensure dependencies match the new system

## macOS Version Differences

AudioScribe requires macOS 15.0+. If transferring between different macOS versions:

**Same major version (e.g., 15.0 → 15.2):**
- Should work without issues
- May need to rebuild dependencies

**Different major version (e.g., 14.x → 15.x):**
- Rebuild dependencies: `./scripts/setup_dependencies.sh`
- Test thoroughly: `./scripts/validate_setup.sh`
- Check for breaking changes in release notes

## Apple Silicon vs Intel

AudioScribe is optimized for Apple Silicon but the transfer process handles both:

**Apple Silicon → Apple Silicon:**
- Direct transfer works
- Full Core ML acceleration

**Intel → Apple Silicon:**
- Must rebuild all dependencies
- Gains Core ML acceleration

**Apple Silicon → Intel:**
- Must rebuild all dependencies
- May be slower (no Core ML)

The setup script automatically detects architecture and builds appropriately.

## Permissions on New Mac

After transfer, grant **BOTH** required permissions:

1. **Screen Recording Permission:**
   - Open **System Settings** → **Privacy & Security** → **Screen Recording**
   - Enable checkbox for Terminal (or your app launcher)

2. **Microphone Permission:**
   - Open **System Settings** → **Privacy & Security** → **Microphone**
   - Enable checkbox for Terminal (or your app launcher)

3. **Restart Terminal** after granting both permissions
4. Test: `python scripts/test_audio.py`

## Checklist for Successful Transfer

- [ ] Transfer project files to new Mac
- [ ] Run `./scripts/setup_dependencies.sh`
- [ ] Grant Screen Recording permission
- [ ] Run `./scripts/validate_setup.sh`
- [ ] Test GUI: `audioscribe-gui`
- [ ] Verify audio capture works
- [ ] Verify transcription works

## Troubleshooting Transfer Issues

### Binaries don't work

**Error:** `Bad CPU type in executable`

**Solution:** Rebuild dependencies
```bash
./scripts/setup_dependencies.sh
```

### Config paths are wrong

**Error:** `FileNotFoundError: /Users/olduser/...`

**Solution:** Run setup to update paths
```bash
./scripts/setup_dependencies.sh
```

Or manually edit `config/audioscribe.toml`

### Python version mismatch

**Error:** `This Python version is not supported`

**Solution:** Use Python 3.11+
```bash
python3 --version
# If < 3.11, install newer Python first
```

### Virtual environment issues

**Error:** Import errors or missing packages

**Solution:** Recreate virtual environment
```bash
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Remote Transfer Tips

### Via SSH/SCP

```bash
# From original Mac to new Mac
scp audioscribe-portable.tar.gz username@newmac.local:~/Downloads/
```

### Via Cloud Storage

```bash
# Upload from original Mac
# Download to new Mac
cd ~/Documents
tar -xzf ~/Downloads/audioscribe-portable.tar.gz
cd AudioScribe
./scripts/setup_dependencies.sh
```

### Via Git

```bash
# Commit configuration changes on original Mac
cd AudioScribe
git add config/audioscribe.toml
git commit -m "Update configuration"
git push

# Clone on new Mac
git clone https://github.com/alanbanks229/AudioScribe.git
cd AudioScribe
./scripts/setup_dependencies.sh
./scripts/download_models.sh
```

## Backup Strategy

For long-term portability, maintain:

1. **Git repository** - Version-controlled code
2. **Configuration backups** - Save working `audioscribe.toml`
3. **Model cache** - Keep whisper models backed up (avoid re-downloading)

## Summary

The easiest way to move AudioScribe to another Mac:

1. Copy the entire directory
2. Run `./scripts/setup_dependencies.sh` on the new machine
3. Run `./scripts/validate_setup.sh` to verify
4. Grant Screen Recording permission
5. Start using AudioScribe

All paths and architecture-specific binaries are automatically handled by the setup scripts.
