"""AudioScribe pipeline orchestration.

This module coordinates audio capture, speech-to-text transcription, and
speaker diarization to produce a stream of timestamped, speaker-labeled
transcription events.
"""

from __future__ import annotations

from dataclasses import asdict
import json
import logging
import time
from typing import Callable

import numpy as np

from .audio_sources import AudioSource, AudioTeeSource
from .config import PipelineConfig
from .diarization import DiarizationBackend, build_diarization_backend
from .events import DiarizationEvent, TranscriptSegment
from .stt_whispercpp import WhisperCppBackend, WhisperCppConfig

LOG = logging.getLogger(__name__)


class MacOSPipeline:
    """Main pipeline for audio capture, transcription, and speaker diarization.

    Orchestrates the complete AudioScribe pipeline:
    1. Captures system audio via AudioTee
    2. Transcribes speech using whisper.cpp
    3. Identifies speakers and generates diarization events

    The pipeline can run for a specified duration or indefinitely, emitting
    DiarizationEvent objects via callback as transcripts are generated.
    """

    def __init__(self, config: PipelineConfig) -> None:
        """Initialize the pipeline with the given configuration.

        Args:
            config: PipelineConfig with audio, STT, and diarization settings
        """
        self.config = config
        self.audio_source = self._build_audio_source(config)
        self.stt_backend = self._build_stt_backend(config)
        self.diar_backend = self._build_diar_backend(config)
        self._running = False

    def _build_audio_source(self, cfg: PipelineConfig) -> AudioSource:
        if cfg.audio.source != "audiotee":
            raise ValueError(f"unsupported audio source: {cfg.audio.source}")

        return AudioTeeSource(
            audiotee_bin=cfg.audio.audiotee_bin,
            sample_rate=cfg.audio.sample_rate,
            channels=cfg.audio.channels,
            chunk_samples=cfg.audio.chunk_samples,
            chunk_duration=cfg.audio.chunk_duration,
            include_processes=cfg.audio.include_processes,
            exclude_processes=cfg.audio.exclude_processes,
            mute=cfg.audio.mute,
        )

    def _build_stt_backend(self, cfg: PipelineConfig) -> WhisperCppBackend:
        if cfg.stt.engine != "whisper_cpp":
            raise ValueError(f"unsupported stt engine: {cfg.stt.engine}")

        stt_cfg = WhisperCppConfig(
            whisper_bin=cfg.stt.whisper_bin,
            model_path=cfg.stt.model_path,
            language=cfg.stt.language,
            sample_rate=cfg.audio.sample_rate,
            segment_seconds=cfg.stt.segment_seconds,
            threads=cfg.stt.threads,
            use_tinydiarize=cfg.stt.use_tinydiarize,
        )
        return WhisperCppBackend(stt_cfg)

    def _build_diar_backend(self, cfg: PipelineConfig) -> DiarizationBackend:
        return build_diarization_backend(
            mode=cfg.diarization.mode,
            hidden_fallback=cfg.diarization.hidden_fallback,
            max_speakers=cfg.diarization.max_speakers,
        )

    def start(self) -> None:
        if self._running:
            return
        self.audio_source.start()
        self._running = True

    def stop(self) -> None:
        self._running = False
        self.audio_source.stop()

    def _emit(
        self,
        transcript_segments: list[TranscriptSegment],
        callback: Callable[[DiarizationEvent], None] | None,
    ) -> list[DiarizationEvent]:
        events = self.diar_backend.consume_transcripts(transcript_segments)
        if callback:
            for event in events:
                callback(event)
        return events

    def run_for(
        self,
        duration_sec: float | None,
        callback: Callable[[DiarizationEvent], None] | None = None,
    ) -> list[DiarizationEvent]:
        """Run the pipeline for a specified duration or indefinitely.

        Captures audio, transcribes, diarizes, and emits events in real-time.
        Blocks until the duration expires or stop() is called.

        Args:
            duration_sec: Duration to run in seconds. If None, runs until stop() is called.
            callback: Optional callback function invoked for each DiarizationEvent.

        Returns:
            List of all DiarizationEvent objects generated during the run
        """
        self.start()
        started = time.monotonic()
        out: list[DiarizationEvent] = []

        try:
            while self._running:
                if duration_sec is not None and (time.monotonic() - started) >= duration_sec:
                    break

                chunk = self.audio_source.read_chunk(timeout_sec=1.0)
                if chunk is None:
                    continue
                if not isinstance(chunk, np.ndarray) or chunk.size == 0:
                    continue

                segments = self.stt_backend.ingest(chunk)
                if segments:
                    out.extend(self._emit(segments, callback))

            tail_segments = self.stt_backend.flush()
            if tail_segments:
                out.extend(self._emit(tail_segments, callback))

            return out
        finally:
            self.stop()

    def probe_audio(self, duration_sec: float) -> dict[str, object]:
        self.start()
        samples = 0
        chunks = 0
        started = time.monotonic()

        try:
            while (time.monotonic() - started) < duration_sec:
                chunk = self.audio_source.read_chunk(timeout_sec=1.0)
                if chunk is None:
                    continue
                samples += len(chunk)
                chunks += 1

            elapsed = max(0.001, time.monotonic() - started)
            return {
                "elapsed_sec": round(elapsed, 3),
                "chunks": chunks,
                "samples": samples,
                "sample_rate": self.config.audio.sample_rate,
                "effective_sample_rate": round(samples / elapsed, 2),
                "source": self.config.audio.source,
            }
        finally:
            self.stop()


def print_event_json(event: DiarizationEvent) -> None:
    print(json.dumps(event.to_dict(), ensure_ascii=False), flush=True)


def print_segment_json(segment: TranscriptSegment) -> None:
    print(json.dumps(asdict(segment), ensure_ascii=False), flush=True)
