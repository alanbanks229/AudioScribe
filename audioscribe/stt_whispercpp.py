from __future__ import annotations

from dataclasses import dataclass
import json
import logging
from pathlib import Path
import subprocess
import tempfile
import wave

import numpy as np

from .events import TranscriptSegment

LOG = logging.getLogger(__name__)


class STTBackendError(RuntimeError):
    pass


@dataclass(slots=True)
class WhisperCppConfig:
    whisper_bin: str
    model_path: str
    language: str = "en"
    sample_rate: int = 16000
    segment_seconds: float = 8.0
    threads: int = 4
    use_tinydiarize: bool = False


class WhisperCppBackend:
    def __init__(self, cfg: WhisperCppConfig) -> None:
        self.cfg = cfg
        self._segment_samples = int(cfg.segment_seconds * cfg.sample_rate)
        self._buffer: list[np.ndarray] = []
        self._buffer_samples = 0
        self._consumed_samples = 0
        self._segment_index = 0

    def _write_wav(self, path: Path, samples: np.ndarray) -> None:
        pcm = np.clip(samples * 32767.0, -32768, 32767).astype(np.int16)
        with wave.open(str(path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(self.cfg.sample_rate)
            wf.writeframes(pcm.tobytes())

    def _build_cmd(self, wav_path: Path, out_prefix: Path) -> list[str]:
        cmd = [
            self.cfg.whisper_bin,
            "-m",
            self.cfg.model_path,
            "-f",
            str(wav_path),
            "-l",
            self.cfg.language,
            "-ojf",
            "-of",
            str(out_prefix),
            "-t",
            str(self.cfg.threads),
            "-np",
        ]

        # Lower no-speech threshold from default 0.60 to 0.30 for better detection
        cmd.extend(["--no-speech-thold", "0.30"])
        # Lower logprob threshold from -1.00 to -0.80 to be more lenient
        cmd.extend(["--logprob-thold", "-0.80"])

        if self.cfg.use_tinydiarize:
            cmd.append("-tdrz")

        return cmd

    @staticmethod
    def _segment_confidence(seg: dict[str, object]) -> float:
        tokens = seg.get("tokens", [])
        if not isinstance(tokens, list) or not tokens:
            return 0.0
        ps = [float(tok.get("p", 0.0)) for tok in tokens if isinstance(tok, dict)]
        if not ps:
            return 0.0
        return float(sum(ps) / len(ps))

    def _transcribe_segment(self, samples: np.ndarray, start_sample: int) -> list[TranscriptSegment]:
        whisper_bin = Path(self.cfg.whisper_bin)
        if not whisper_bin.exists():
            raise STTBackendError(f"whisper binary not found: {whisper_bin}")

        model_path = Path(self.cfg.model_path)
        if not model_path.exists():
            raise STTBackendError(f"whisper model not found: {model_path}")

        with tempfile.TemporaryDirectory(prefix="audioscribe_whisper_") as td:
            temp_dir = Path(td)
            wav_path = temp_dir / f"seg_{self._segment_index:06d}.wav"
            out_prefix = temp_dir / f"seg_{self._segment_index:06d}"

            self._write_wav(wav_path, samples)

            # Debug: Log audio statistics
            audio_min = float(samples.min())
            audio_max = float(samples.max())
            audio_mean = float(np.mean(np.abs(samples)))
            audio_rms = float(np.sqrt(np.mean(samples**2)))
            LOG.info(
                f"Audio stats: min={audio_min:.4f}, max={audio_max:.4f}, "
                f"mean_abs={audio_mean:.4f}, rms={audio_rms:.4f}"
            )

            cmd = self._build_cmd(wav_path, out_prefix)
            proc = subprocess.run(
                cmd,
                check=False,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            if proc.returncode != 0:
                err = proc.stderr.strip() or proc.stdout.strip()
                raise STTBackendError(f"whisper-cli failed (code={proc.returncode}): {err}")

            json_path = Path(f"{out_prefix}.json")
            if not json_path.exists():
                return []

            payload = json.loads(json_path.read_text(encoding="utf-8"))
            transcription = payload.get("transcription", [])
            if not isinstance(transcription, list):
                return []

            base_ms = int((start_sample / self.cfg.sample_rate) * 1000)
            result: list[TranscriptSegment] = []

            for seg in transcription:
                if not isinstance(seg, dict):
                    continue
                offsets = seg.get("offsets", {})
                if not isinstance(offsets, dict):
                    continue

                seg_start = int(offsets.get("from", 0))
                seg_end = int(offsets.get("to", 0))
                text = str(seg.get("text", "")).strip()
                if not text:
                    continue

                speaker_turn_next = bool(seg.get("speaker_turn_next", False))
                confidence = self._segment_confidence(seg)
                result.append(
                    TranscriptSegment(
                        start_ms=base_ms + seg_start,
                        end_ms=base_ms + seg_end,
                        text=text,
                        confidence=confidence,
                        speaker_turn_next=speaker_turn_next,
                    )
                )

            return result

    def _pop_samples(self, n: int) -> np.ndarray:
        out_parts: list[np.ndarray] = []
        remaining = n

        while remaining > 0 and self._buffer:
            chunk = self._buffer[0]
            if len(chunk) <= remaining:
                out_parts.append(chunk)
                remaining -= len(chunk)
                self._buffer.pop(0)
            else:
                out_parts.append(chunk[:remaining])
                self._buffer[0] = chunk[remaining:]
                remaining = 0

        consumed = n - remaining
        self._buffer_samples -= consumed
        if consumed <= 0:
            return np.array([], dtype=np.float32)
        return np.concatenate(out_parts).astype(np.float32, copy=False)

    def ingest(self, chunk: np.ndarray) -> list[TranscriptSegment]:
        if chunk.size == 0:
            return []

        self._buffer.append(chunk.astype(np.float32, copy=False))
        self._buffer_samples += len(chunk)

        out: list[TranscriptSegment] = []
        while self._buffer_samples >= self._segment_samples:
            segment = self._pop_samples(self._segment_samples)
            if segment.size == 0:
                break
            out.extend(self._transcribe_segment(segment, self._consumed_samples))
            self._consumed_samples += len(segment)
            self._segment_index += 1

        return out

    def flush(self) -> list[TranscriptSegment]:
        # Ignore tiny tails to reduce noisy fragments.
        min_tail = int(0.5 * self.cfg.sample_rate)
        if self._buffer_samples < min_tail:
            self._buffer.clear()
            self._buffer_samples = 0
            return []

        tail = self._pop_samples(self._buffer_samples)
        if tail.size == 0:
            return []

        out = self._transcribe_segment(tail, self._consumed_samples)
        self._consumed_samples += len(tail)
        self._segment_index += 1
        return out
