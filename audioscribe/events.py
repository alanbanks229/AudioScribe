from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(slots=True)
class TranscriptSegment:
    start_ms: int
    end_ms: int
    text: str
    confidence: float
    speaker_turn_next: bool = False


@dataclass(slots=True)
class DiarizationEvent:
    start_ms: int
    end_ms: int
    text: str
    speaker_id: str
    mode: str
    confidence: float
    source: str = "pipeline"

    def to_dict(self) -> dict[str, object]:
        return asdict(self)
