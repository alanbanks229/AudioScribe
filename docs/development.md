# AudioScribe Development Guide

This guide covers setting up a development environment for AudioScribe.

## Prerequisites

- macOS 15.0 or later
- Python 3.11+
- Xcode Command Line Tools
- Git

## Setting Up Development Environment

### 1. Clone and Install in Editable Mode

```bash
git clone https://github.com/alanbanks229/AudioScribe.git
cd AudioScribe

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install in editable mode
pip install -e .
```

This installs AudioScribe in "editable" mode, meaning changes to the source code take effect immediately without reinstalling.

### 2. Install Development Dependencies

```bash
pip install pytest pytest-cov black flake8 mypy
```

**Development tools:**
- `pytest` - Test runner
- `pytest-cov` - Coverage reporting
- `black` - Code formatter
- `flake8` - Linter
- `mypy` - Type checker (optional)

### 3. Build External Dependencies

```bash
# Automated
./scripts/setup_dependencies.sh
./scripts/download_models.sh

# Or manually (see QUICKSTART.md)
```

### 4. Validate Installation

```bash
./scripts/validate_setup.sh
```

## Running Tests

### Run All Tests

```bash
pytest tests/ -v
```

### With Coverage

```bash
pytest tests/ --cov=audioscribe --cov-report=html
```

View coverage report:
```bash
open htmlcov/index.html
```

### Run Specific Test File

```bash
pytest tests/test_config.py -v
```

### Run Specific Test

```bash
pytest tests/test_config.py::test_load_pipeline_config -v
```

## Code Quality

### Format Code

```bash
# Format all Python files
black audioscribe tests scripts

# Check formatting without modifying
black --check audioscribe tests scripts
```

**Note:** Black uses 88 character line length by default. For this project, we use 120 characters (configured in `pyproject.toml`).

### Lint Code

```bash
# Check for style issues
flake8 audioscribe tests scripts
```

### Type Check (Optional)

```bash
# Run mypy type checker
mypy audioscribe --ignore-missing-imports
```

## Project Structure

```
AudioScribe/
├── audioscribe/              # Main Python package
│   ├── __init__.py          # Package initialization
│   ├── cli.py               # CLI entry point
│   ├── gui.py               # GUI entry point
│   ├── config.py            # Configuration loading
│   ├── pipeline.py          # Main pipeline orchestration
│   ├── audio_sources.py     # Audio capture (AudioTee)
│   ├── stt_whispercpp.py    # Speech-to-text backend
│   ├── diarization.py       # Speaker identification
│   ├── events.py            # Event data structures
│   └── timeline.py          # Timeline data structures
│
├── config/                   # Configuration files
│   ├── audioscribe.toml     # Your active config (gitignored)
│   └── audioscribe.example.toml  # Template config
│
├── scripts/                  # Setup and utility scripts
│   ├── setup_dependencies.sh
│   ├── download_models.sh
│   └── validate_setup.sh
│
├── tests/                    # Test suite
│   ├── test_pipeline.py
│   ├── test_config.py
│   └── test_diarization.py
│
├── docs/                     # Documentation
│   ├── architecture.md
│   ├── configuration.md
│   ├── installation.md
│   ├── troubleshooting.md
│   ├── portability.md
│   └── development.md (this file)
│
├── QUICKSTART.md            # Quick start guide
├── CONTRIBUTING.md          # Contribution guidelines
├── README.md                # Main documentation
├── pyproject.toml           # Package metadata
└── LICENSE                  # MIT License
```

## Key Components

### Audio Capture

**File:** `audioscribe/audio_sources.py`

Handles system audio capture via AudioTee:

```python
class AudioTeeSource:
    def start(self) -> None:
        """Start audio capture subprocess"""

    def read_chunk(self, timeout_sec: float) -> np.ndarray | None:
        """Read audio chunk from subprocess"""

    def stop(self) -> None:
        """Stop audio capture and cleanup"""
```

### Speech-to-Text

**File:** `audioscribe/stt_whispercpp.py`

Interfaces with whisper.cpp for transcription:

```python
class WhisperCppBackend:
    def ingest(self, audio: np.ndarray) -> List[TranscriptSegment]:
        """Process audio and return transcript segments"""

    def flush(self) -> List[TranscriptSegment]:
        """Flush remaining audio buffer"""
```

### Diarization

**File:** `audioscribe/diarization.py`

Handles speaker identification:

```python
class DiarizationBackend:
    def process(self, segment: TranscriptSegment) -> DiarizationEvent:
        """Identify speaker and create diarization event"""
```

### Pipeline

**File:** `audioscribe/pipeline.py`

Orchestrates all components:

```python
class MacOSPipeline:
    def start(self) -> None:
        """Initialize and start pipeline"""

    def run_for(self, duration: float) -> None:
        """Run pipeline for specified duration"""

    def stop(self) -> None:
        """Stop pipeline and cleanup"""
```

## Making Changes

### 1. Create Feature Branch

```bash
git checkout -b feature-name
```

### 2. Write Tests First (TDD Recommended)

```bash
# Create test file
touch tests/test_feature.py
```

Example test:
```python
import pytest
from audioscribe.feature import new_function

def test_new_function():
    result = new_function(input_data)
    assert result == expected_output
```

### 3. Implement Feature

Edit relevant files in `audioscribe/`.

### 4. Run Tests

```bash
pytest tests/ -v
```

### 5. Format Code

```bash
black audioscribe tests scripts
```

### 6. Update Documentation

If you changed functionality, update:
- Docstrings in code
- Relevant documentation in `docs/`
- README.md if needed

### 7. Commit Changes

```bash
git add .
git commit -m "Add feature: clear description"
```

### 8. Push and Create PR

```bash
git push origin feature-name
```

Then create a Pull Request on GitHub.

## Debugging

### Enable Verbose Logging

```bash
audioscribe-cli --verbose --config config/audioscribe.toml test-pipeline --duration 30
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

### Debug in IDE

Use your IDE's debugger (VS Code, PyCharm, etc.) to set breakpoints and step through code.

Example VS Code `launch.json`:
```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "AudioScribe GUI",
            "type": "python",
            "request": "launch",
            "module": "audioscribe.gui",
            "console": "integratedTerminal"
        },
        {
            "name": "AudioScribe CLI",
            "type": "python",
            "request": "launch",
            "module": "audioscribe.cli",
            "args": ["--config", "config/audioscribe.toml", "test-pipeline", "--duration", "30"],
            "console": "integratedTerminal"
        }
    ]
}
```

## Common Development Tasks

### Add New Configuration Option

1. Update `config.py` dataclasses
2. Update `config/audioscribe.example.toml`
3. Update `docs/configuration.md`
4. Add tests in `tests/test_config.py`

### Add New STT Backend

1. Implement backend in new file (e.g., `stt_vosk.py`)
2. Follow `WhisperCppBackend` interface
3. Register in `pipeline.py`
4. Add configuration support
5. Add tests

### Add New Audio Source

1. Implement source in `audio_sources.py`
2. Follow `AudioSource` protocol
3. Register in configuration
4. Add tests

### Improve Diarization

1. Edit `diarization.py`
2. Add new mode or improve existing logic
3. Update tests
4. Document changes

## Architecture Overview

See [Architecture Guide](architecture.md) for detailed system design.

**Key concepts:**
- **Pipeline:** Coordinates all components
- **Audio Source:** Captures system audio
- **STT Backend:** Converts audio to text
- **Diarization:** Identifies speakers
- **Events:** Data structures for pipeline communication

## Performance Profiling

### CPU Profiling

```bash
python -m cProfile -o profile.stats audioscribe/cli.py --config config/audioscribe.toml test-pipeline --duration 30
```

Analyze results:
```bash
python -m pstats profile.stats
```

### Memory Profiling

```bash
pip install memory_profiler
python -m memory_profiler audioscribe/cli.py --config config/audioscribe.toml test-pipeline --duration 30
```

## Release Process

(For maintainers)

1. Update version in `audioscribe/__init__.py`
2. Update CHANGELOG.md
3. Run full test suite
4. Create git tag: `git tag v1.0.0`
5. Push tag: `git push origin v1.0.0`
6. Create GitHub release

## Getting Help

- **Documentation:** Check `docs/` directory
- **Issues:** Search [GitHub Issues](https://github.com/alanbanks229/AudioScribe/issues)
- **Architecture:** Read [architecture.md](architecture.md)
- **Examples:** Look at existing code in `audioscribe/`

## Best Practices

1. **Write tests** for new features
2. **Format code** with black before committing
3. **Update documentation** when changing functionality
4. **Follow existing patterns** in the codebase
5. **Keep PRs focused** - one feature or fix per PR
6. **Write clear commit messages**
7. **Test on real audio** before submitting PR

## Useful Resources

- [whisper.cpp Documentation](https://github.com/ggerganov/whisper.cpp)
- [PyQt6 Documentation](https://www.riverbankcomputing.com/static/Docs/PyQt6/)
- [Black Code Style](https://black.readthedocs.io/)
- [pytest Documentation](https://docs.pytest.org/)

---

Happy coding! If you have questions, open an issue or discussion on GitHub.
