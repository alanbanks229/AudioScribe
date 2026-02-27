"""Test configuration loading."""

import pytest
from pathlib import Path
from audioscribe.config import load_pipeline_config


def test_load_config(sample_config_path):
    """Test loading configuration from TOML file."""
    config = load_pipeline_config(sample_config_path)
    assert config.audio.sample_rate == 16000
    assert config.stt.language == "en"
    assert config.diarization.mode == "turn_only"


def test_config_missing_audiotee_bin(tmp_path):
    """Test that config loading raises ValueError when audiotee_bin is missing."""
    config_file = tmp_path / "test.toml"
    config_file.write_text("""
[audio]
sample_rate = 16000

[stt]
whisper_bin = "/path/to/whisper"
model_path = "/path/to/model.bin"

[diarization]
mode = "turn_only"
""")

    with pytest.raises(ValueError, match="audiotee_bin not configured"):
        load_pipeline_config(str(config_file))


def test_config_missing_whisper_bin(tmp_path):
    """Test that config loading raises ValueError when whisper_bin is missing."""
    config_file = tmp_path / "test.toml"
    config_file.write_text("""
[audio]
audiotee_bin = "/path/to/audiotee"

[stt]
model_path = "/path/to/model.bin"

[diarization]
mode = "turn_only"
""")

    with pytest.raises(ValueError, match="whisper_bin not configured"):
        load_pipeline_config(str(config_file))


def test_config_missing_model_path(tmp_path):
    """Test that config loading raises ValueError when model_path is missing."""
    config_file = tmp_path / "test.toml"
    config_file.write_text("""
[audio]
audiotee_bin = "/path/to/audiotee"

[stt]
whisper_bin = "/path/to/whisper"

[diarization]
mode = "turn_only"
""")

    with pytest.raises(ValueError, match="model_path not configured"):
        load_pipeline_config(str(config_file))


def test_config_invalid_toml_syntax(tmp_path):
    """Test that invalid TOML syntax raises an error."""
    config_file = tmp_path / "invalid.toml"
    config_file.write_text("this is not valid toml [[[")

    with pytest.raises(Exception):  # tomllib will raise TOMLDecodeError
        load_pipeline_config(str(config_file))


def test_config_path_expansion(tmp_path):
    """Test that ~ in paths is expanded."""
    config_file = tmp_path / "test.toml"
    config_file.write_text("""
[audio]
audiotee_bin = "~/path/to/audiotee"

[stt]
whisper_bin = "~/path/to/whisper"
model_path = "~/path/to/model.bin"

[diarization]
mode = "turn_only"
""")

    config = load_pipeline_config(str(config_file))
    # Path should be expanded (~ replaced with home directory)
    assert "~" not in config.audio.audiotee_bin
    assert "~" not in config.stt.whisper_bin
    assert "~" not in config.stt.model_path
