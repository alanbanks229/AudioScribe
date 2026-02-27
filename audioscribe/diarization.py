from __future__ import annotations

from abc import ABC, abstractmethod
import logging
import re

from .events import DiarizationEvent, TranscriptSegment

LOG = logging.getLogger(__name__)
SPEAKER_TURN_TAG = re.compile(r"\[SPEAKER_TURN\]")


class DiarizationBackend(ABC):
    @abstractmethod
    def consume_transcripts(self, segments: list[TranscriptSegment]) -> list[DiarizationEvent]:
        raise NotImplementedError

    @abstractmethod
    def reset(self) -> None:
        raise NotImplementedError


class TurnOnlyDiarizationBackend(DiarizationBackend):
    def __init__(self, max_speakers: int = 2) -> None:
        self.max_speakers = max(2, max_speakers)
        self._speaker_index = 1

    def _advance(self) -> None:
        self._speaker_index = (self._speaker_index % self.max_speakers) + 1

    def consume_transcripts(self, segments: list[TranscriptSegment]) -> list[DiarizationEvent]:
        out: list[DiarizationEvent] = []
        for seg in segments:
            turn_by_tag = bool(SPEAKER_TURN_TAG.search(seg.text))
            text = SPEAKER_TURN_TAG.sub("", seg.text).strip()
            if not text:
                continue

            out.append(
                DiarizationEvent(
                    start_ms=seg.start_ms,
                    end_ms=seg.end_ms,
                    text=text,
                    speaker_id=f"speaker_{self._speaker_index}",
                    mode="turn_only",
                    confidence=max(0.2, seg.confidence),
                    source="whisper_tinydiarize" if turn_by_tag or seg.speaker_turn_next else "turn_heuristic",
                )
            )
            if seg.speaker_turn_next or turn_by_tag:
                self._advance()

        return out

    def reset(self) -> None:
        self._speaker_index = 1


class MlxSpeakerIdBackend(DiarizationBackend):
    """
    MLX-targeted diarization backend.

    This backend intentionally keeps a hidden fallback path while MLX speaker
    embedding support is still R&D-level in this repository.
    """

    def __init__(self, hidden_fallback: bool = True, max_speakers: int = 2) -> None:
        self.hidden_fallback = hidden_fallback
        self._turn_backend = TurnOnlyDiarizationBackend(max_speakers=max_speakers)
        self._mlx_available = False
        try:
            import mlx.core  # type: ignore  # optional dependency

            self._mlx_available = True
        except Exception:
            self._mlx_available = False

        if not self._mlx_available:
            LOG.info("MLX backend unavailable; hidden fallback is active")

    def consume_transcripts(self, segments: list[TranscriptSegment]) -> list[DiarizationEvent]:
        if self._mlx_available:
            # Placeholder R&D path: currently same behavior, but mode/source identify
            # that this path can be swapped with MLX embeddings without API changes.
            out = self._turn_backend.consume_transcripts(segments)
            for event in out:
                event.mode = "speaker_id"
                event.source = "mlx_rnd_proxy"
            return out

        if self.hidden_fallback:
            out = self._turn_backend.consume_transcripts(segments)
            for event in out:
                event.mode = "turn_only"
                event.source = "hidden_fallback"
            return out

        return []

    def reset(self) -> None:
        self._turn_backend.reset()


def build_diarization_backend(mode: str, hidden_fallback: bool, max_speakers: int) -> DiarizationBackend:
    normalized = mode.strip().lower()
    if normalized == "turn_only":
        return TurnOnlyDiarizationBackend(max_speakers=max_speakers)
    if normalized == "speaker_id":
        return MlxSpeakerIdBackend(hidden_fallback=hidden_fallback, max_speakers=max_speakers)
    if normalized == "auto":
        return MlxSpeakerIdBackend(hidden_fallback=hidden_fallback, max_speakers=max_speakers)
    raise ValueError(f"unsupported diarization mode: {mode}")
