"""Tests for AudioScribe pipeline."""

import pytest
from audioscribe.config import PipelineConfig, AudioConfig, STTConfig, DiarizationConfig
from audioscribe.pipeline import MacOSPipeline


def test_pipeline_initialization_with_invalid_audio_source():
    """Test that pipeline rejects unsupported audio sources."""
    config = PipelineConfig(
        audio=AudioConfig(
            source="invalid_source",
            audiotee_bin="/fake/path/audiotee",
        ),
        stt=STTConfig(
            whisper_bin="/fake/path/whisper",
            model_path="/fake/path/model.bin",
        ),
    )

    with pytest.raises(ValueError, match="unsupported audio source"):
        MacOSPipeline(config)


def test_pipeline_initialization_with_invalid_stt_engine():
    """Test that pipeline rejects unsupported STT engines."""
    config = PipelineConfig(
        audio=AudioConfig(
            audiotee_bin="/fake/path/audiotee",
        ),
        stt=STTConfig(
            engine="invalid_engine",
            whisper_bin="/fake/path/whisper",
            model_path="/fake/path/model.bin",
        ),
    )

    with pytest.raises(ValueError, match="unsupported stt engine"):
        MacOSPipeline(config)


def test_pipeline_initialization_succeeds_with_valid_config():
    """Test that pipeline initialization succeeds with valid config."""
    config = PipelineConfig(
        audio=AudioConfig(
            audiotee_bin="/fake/path/audiotee",
        ),
        stt=STTConfig(
            whisper_bin="/fake/path/whisper",
            model_path="/fake/path/model.bin",
        ),
    )

    # Pipeline should initialize successfully (actual operations will fail, but init should work)
    pipeline = MacOSPipeline(config)
    assert pipeline is not None
    assert pipeline.config == config


def test_diarization_modes():
    """Test that different diarization modes are accepted."""
    for mode in ["auto", "speaker_id", "turn_only"]:
        config = PipelineConfig(
            audio=AudioConfig(
                audiotee_bin="/fake/path/audiotee",
            ),
            stt=STTConfig(
                whisper_bin="/fake/path/whisper",
                model_path="/fake/path/model.bin",
            ),
            diarization=DiarizationConfig(mode=mode),
        )
        # Should not raise during config creation
        assert config.diarization.mode == mode


def test_pipeline_with_nonexistent_binary():
    """Test that pipeline with nonexistent binary initializes but will fail on use."""
    config = PipelineConfig(
        audio=AudioConfig(
            audiotee_bin="/nonexistent/path/audiotee",
        ),
        stt=STTConfig(
            whisper_bin="/fake/path/whisper",
            model_path="/fake/path/model.bin",
        ),
    )

    # Pipeline should initialize (actual failure happens on start(), not __init__)
    pipeline = MacOSPipeline(config)
    assert pipeline is not None
