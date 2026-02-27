"""AudioScribe configuration loading and validation.

This module handles loading configuration from TOML files and provides
dataclasses for audio capture, speech-to-text, and diarization settings.
Validates that required paths are configured and expands user paths (~).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import tomllib

DEFAULT_AUDIO_TEE_BIN = None  # Require config file
DEFAULT_WHISPER_BIN = None  # Require config file
DEFAULT_WHISPER_MODEL = None  # Require config file


@dataclass(slots=True)
class AudioConfig:
    source: str = "audiotee"
    audiotee_bin: str = DEFAULT_AUDIO_TEE_BIN
    sample_rate: int = 16000
    channels: int = 1
    chunk_samples: int = 2048
    chunk_duration: float = 0.2
    include_processes: list[int] = field(default_factory=list)
    exclude_processes: list[int] = field(default_factory=list)
    mute: bool = False


@dataclass(slots=True)
class STTConfig:
    engine: str = "whisper_cpp"
    whisper_bin: str = DEFAULT_WHISPER_BIN
    model_path: str = DEFAULT_WHISPER_MODEL
    language: str = "en"
    segment_seconds: float = 8.0
    use_tinydiarize: bool = False
    threads: int = 4


@dataclass(slots=True)
class DiarizationConfig:
    mode: str = "auto"  # auto | speaker_id | turn_only
    hidden_fallback: bool = True
    max_speakers: int = 6


@dataclass(slots=True)
class PipelineConfig:
    audio: AudioConfig = field(default_factory=AudioConfig)
    stt: STTConfig = field(default_factory=STTConfig)
    diarization: DiarizationConfig = field(default_factory=DiarizationConfig)


def _expand_path(value: str | None) -> str | None:
    if value is None:
        return None
    return str(Path(value).expanduser())


def load_pipeline_config(path: str | None = None) -> PipelineConfig:
    """Load and validate pipeline configuration from TOML file.

    Reads configuration from the specified TOML file, validates that required
    paths (audiotee_bin, whisper_bin, model_path) are configured, and expands
    user home directory paths.

    Args:
        path: Path to configuration TOML file. If None, returns default config
              (which will fail validation if required paths are not set).

    Returns:
        PipelineConfig with loaded settings

    Raises:
        ValueError: If required paths (audiotee_bin, whisper_bin, model_path)
                   are not configured in the file
    """
    cfg = PipelineConfig()
    if not path:
        cfg.audio.audiotee_bin = _expand_path(cfg.audio.audiotee_bin)
        cfg.stt.whisper_bin = _expand_path(cfg.stt.whisper_bin)
        cfg.stt.model_path = _expand_path(cfg.stt.model_path)
        return cfg

    data = tomllib.loads(Path(path).read_text(encoding="utf-8"))

    audio_data = data.get("audio", {})
    for key in audio_data:
        if hasattr(cfg.audio, key):
            setattr(cfg.audio, key, audio_data[key])

    stt_data = data.get("stt", {})
    for key in stt_data:
        if hasattr(cfg.stt, key):
            setattr(cfg.stt, key, stt_data[key])

    diar_data = data.get("diarization", {})
    for key in diar_data:
        if hasattr(cfg.diarization, key):
            setattr(cfg.diarization, key, diar_data[key])

    cfg.audio.audiotee_bin = _expand_path(cfg.audio.audiotee_bin)
    cfg.stt.whisper_bin = _expand_path(cfg.stt.whisper_bin)
    cfg.stt.model_path = _expand_path(cfg.stt.model_path)

    # Validate required paths are configured
    if not cfg.audio.audiotee_bin:
        raise ValueError(
            "audiotee_bin not configured. Please set it in config/audioscribe.toml\n"
            'Example: audiotee_bin = "/path/to/external/audiotee/.build/arm64-apple-macosx/release/audiotee"'
        )
    if not cfg.stt.whisper_bin:
        raise ValueError(
            "whisper_bin not configured. Please set it in config/audioscribe.toml\n"
            'Example: whisper_bin = "/path/to/external/whisper.cpp/build/bin/whisper-cli"'
        )
    if not cfg.stt.model_path:
        raise ValueError(
            "model_path not configured. Please set it in config/audioscribe.toml\n"
            'Example: model_path = "/path/to/external/whisper.cpp/models/ggml-small.en.bin"'
        )

    return cfg
