# Contributing to AudioScribe

Thank you for your interest in contributing to AudioScribe!

## How to Contribute

1. **Fork the repository**
2. **Create a feature branch:** `git checkout -b feature-name`
3. **Make your changes**
4. **Run tests:** `pytest tests/`
5. **Run formatter:** `black audioscribe tests scripts`
6. **Commit with descriptive message**
7. **Push and create Pull Request**

## Code Style

- **Python:** 3.11+
- **Formatter:** Black (120 char line length)
- **Docstrings:** Google-style docstrings for public API
- **Type hints:** Where appropriate
- **Testing:** Add tests for new features

## Development Setup

See [Development Guide](docs/development.md) for detailed instructions.

Quick start:

```bash
# Clone and install
git clone https://github.com/alanbanks229/AudioScribe.git
cd AudioScribe
python3 -m venv venv
source venv/bin/activate
pip install -e ".[dev]"

# Install dev dependencies
pip install pytest pytest-cov black flake8
```

## Running Tests

```bash
# Run all tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=audioscribe --cov-report=html

# Specific test file
pytest tests/test_config.py -v
```

## Code Quality Checks

```bash
# Format code
black audioscribe tests scripts

# Check formatting
black --check audioscribe tests scripts

# Lint
flake8 audioscribe tests scripts
```

## Testing Your Changes

Before submitting a PR:

1. **Test audio capture:**
   ```bash
   audioscribe-cli --config config/audioscribe.toml test-audio-capture --duration 10
   ```

2. **Test transcription:**
   ```bash
   audioscribe-cli --config config/audioscribe.toml test-transcription --duration 30
   ```

3. **Test GUI:**
   ```bash
   audioscribe-gui
   ```

4. **Run test suite:**
   ```bash
   pytest tests/ -v
   ```

## Pull Request Process

1. **Update documentation** if you change functionality
2. **Add tests** for new features
3. **Ensure all tests pass**
4. **Format code with black**
5. **Write clear PR description** explaining what and why
6. **Reference any related issues**

## Areas Needing Help

We especially welcome contributions in these areas:

### High Priority

- **Fix setup scripts** - Improve reliability and error handling
- **Cross-platform support** - Linux and Windows audio capture
- **Additional STT engines** - Support for Vosk, Coqui STT, etc.
- **Improved diarization** - Better speaker identification accuracy
- **Test coverage** - More comprehensive test suite

### Medium Priority

- **Performance optimization** - Reduce latency, lower CPU usage
- **Export features** - Save transcripts in various formats (SRT, TXT, JSON)
- **GUI improvements** - Better timeline visualization, search functionality
- **Documentation** - Tutorials, examples, troubleshooting tips

### Nice to Have

- **Batch processing** - Transcribe pre-recorded audio files
- **Speaker profiles** - Save and recognize specific speakers
- **Language support** - Better multilingual handling
- **Keyboard shortcuts** - GUI hotkeys for common actions

## Reporting Bugs

When reporting bugs, please include:

- **System information** (`sw_vers`, `python3 --version`)
- **AudioScribe version** (git commit hash or release tag)
- **Clear description** of the issue
- **Steps to reproduce** the problem
- **Expected behavior** vs. actual behavior
- **Error messages** (full terminal output)
- **Configuration** (sanitized `audioscribe.toml`)

Open an issue: [GitHub Issues](https://github.com/alanbanks229/AudioScribe/issues)

## Suggesting Features

We welcome feature suggestions! Please:

1. **Check existing issues** to avoid duplicates
2. **Describe the use case** - what problem does it solve?
3. **Provide examples** if applicable
4. **Consider implementation** complexity (optional)

## Code Review Process

All submissions require review. We use GitHub pull requests for this purpose. Reviewers will check:

- **Functionality** - Does it work as intended?
- **Tests** - Are there adequate tests?
- **Code quality** - Is it readable and maintainable?
- **Documentation** - Is it properly documented?
- **Style** - Does it follow project conventions?

## Project Structure

Understanding the codebase:

```
audioscribe/
├── cli.py              # CLI entry point
├── gui.py              # GUI entry point
├── config.py           # Configuration loading
├── pipeline.py         # Main pipeline orchestration
├── audio_sources.py    # Audio capture (AudioTee)
├── stt_whispercpp.py   # Speech-to-text backend
├── diarization.py      # Speaker identification
└── events.py           # Event data structures
```

See [Architecture Guide](docs/architecture.md) for detailed system design.

## Communication

- **Issues:** Use GitHub Issues for bug reports and feature requests
- **Discussions:** Use GitHub Discussions for questions and general discussion
- **Pull Requests:** Use PRs for code contributions

## License

By contributing to AudioScribe, you agree that your contributions will be licensed under the MIT License.

## Recognition

Contributors will be recognized in the project README and release notes.

## Getting Help

If you need help contributing:

- Read the [Development Guide](docs/development.md)
- Check existing [Issues](https://github.com/alanbanks229/AudioScribe/issues) and [Pull Requests](https://github.com/alanbanks229/AudioScribe/pulls)
- Ask questions in [GitHub Discussions](https://github.com/alanbanks229/AudioScribe/discussions)

## Code of Conduct

Please be respectful and constructive in all interactions. We're all here to make AudioScribe better!

---

Thank you for contributing to AudioScribe! 🎉
