"""Pytest configuration and fixtures."""

import pytest
from pathlib import Path


@pytest.fixture
def sample_config_path(tmp_path):
    """Create a temporary config file."""
    config_content = """
[audio]
source = "audiotee"
audiotee_bin = "/path/to/audiotee"
sample_rate = 16000

[stt]
engine = "whisper_cpp"
whisper_bin = "/path/to/whisper"
model_path = "/path/to/model.bin"
language = "en"

[diarization]
mode = "turn_only"
"""
    config_file = tmp_path / "test_config.toml"
    config_file.write_text(config_content)
    return config_file
