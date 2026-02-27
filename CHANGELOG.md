# Changelog

All notable changes to AudioScribe will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-02-27

### Production Readiness Release

This is the initial production release of AudioScribe, addressing 8 findings from a pre-production code review.

### Breaking Changes

- **Python 3.11+ now required**: Raised minimum Python version from 3.10 to 3.11 to support native `tomllib` module
- **Configuration file now required**: Removed hardcoded machine-specific path defaults. Users must create and configure `config/audioscribe.toml` with paths to `audiotee`, `whisper-cli`, and model files
- **Repository location**: Project is now hosted at `https://github.com/alanbanks229/AudioScribe`

### Added

- Comprehensive docstrings for public API (cli.py, gui.py, config.py, pipeline.py)
- Minimal test coverage for critical paths (test_cli.py, test_pipeline.py, extended test_config.py)
- Configuration validation with helpful error messages when required paths are missing
- Command-line argument parsing for test_audio.py script

### Changed

- Updated all documentation to use correct entry points (`audioscribe-cli`, `audioscribe-gui` instead of `python apps/cli.py`, `python apps/gui.py`)
- Fixed repository URLs in pyproject.toml to use `alanbanks229/AudioScribe`
- Fixed setup_dependencies.sh to use correct audiotee repository (`makeusabrew/audiotee`)
- Aligned code style: flake8 max-line-length now matches black (120 chars)
- Applied black formatter to all Python files for consistent code style

### Removed

- Hardcoded machine-specific paths in audioscribe/config.py (DEFAULT_AUDIO_TEE_BIN, DEFAULT_WHISPER_BIN, DEFAULT_WHISPER_MODEL)
- Hardcoded path in scripts/test_audio.py
- config/audioscribe.toml from git tracking (now in .gitignore as machine-specific)

### Fixed

- F-001: Python 3.10 compatibility broken (raised minimum to 3.11)
- F-002: Stale documentation paths (fixed 23 references to non-existent `apps/` directory)
- F-003: Placeholder repository URLs (replaced `yourusername` with `alanbanks229`)
- F-004: Machine-specific hardcoded paths (removed all hardcoded paths, require config file)
- F-005: Code style inconsistency (applied black formatter)
- F-006: Conflicting style policy (aligned flake8 with black at 120 chars)
- F-007: Missing docstrings (added docstrings to public API)
- F-008: Insufficient test coverage (added minimal critical path tests)

### Migration Guide

If you're upgrading from a pre-1.0 version:

1. **Update Python**: Ensure you have Python 3.11 or later
   ```bash
   python3 --version  # Should show 3.11 or higher
   ```

2. **Create configuration file**: Copy the example config and update paths
   ```bash
   cp config/audioscribe.example.toml config/audioscribe.toml
   # Edit config/audioscribe.toml with your actual paths
   ```

3. **Update repository references**: If you cloned from a placeholder URL, update your remote
   ```bash
   git remote set-url origin https://github.com/alanbanks229/AudioScribe.git
   ```

4. **Update documentation references**: Use `audioscribe-cli` and `audioscribe-gui` commands instead of `python apps/cli.py` and `python apps/gui.py`

### Acknowledgments

This release addresses findings from a Codex CLI pre-production code review, ensuring AudioScribe meets production-readiness standards for compatibility, portability, and code quality.
