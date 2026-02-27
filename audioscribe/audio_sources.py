from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
import logging
import os
import selectors
import subprocess
import threading
import time
from typing import Callable

import numpy as np

LOG = logging.getLogger(__name__)


class AudioSourceError(RuntimeError):
    pass


@dataclass(slots=True)
class AudioMetadata:
    sample_rate: int
    channels: int
    sample_format: str


class AudioSource(ABC):
    @abstractmethod
    def start(self) -> None:
        raise NotImplementedError

    @abstractmethod
    def stop(self) -> None:
        raise NotImplementedError

    @abstractmethod
    def read_chunk(self, timeout_sec: float = 1.0) -> np.ndarray | None:
        raise NotImplementedError

    @abstractmethod
    def metadata(self) -> AudioMetadata:
        raise NotImplementedError


class AudioTeeSource(AudioSource):
    def __init__(
        self,
        audiotee_bin: str,
        sample_rate: int = 16000,
        channels: int = 1,
        chunk_samples: int = 2048,
        chunk_duration: float = 0.2,
        include_processes: list[int] | None = None,
        exclude_processes: list[int] | None = None,
        mute: bool = False,
        stderr_callback: Callable[[str], None] | None = None,
    ) -> None:
        self.audiotee_bin = audiotee_bin
        self.sample_rate = sample_rate
        self.channels = channels
        self.chunk_samples = chunk_samples
        self.chunk_duration = chunk_duration
        self.include_processes = include_processes or []
        self.exclude_processes = exclude_processes or []
        self.mute = mute
        self.stderr_callback = stderr_callback

        self._proc: subprocess.Popen[bytes] | None = None
        self._stderr_thread: threading.Thread | None = None
        self._running = False
        self._selector: selectors.DefaultSelector | None = None

    def metadata(self) -> AudioMetadata:
        return AudioMetadata(
            sample_rate=self.sample_rate,
            channels=1,
            sample_format="float32",
        )

    def start(self) -> None:
        if self._running:
            return

        cmd = [
            self.audiotee_bin,
            "--sample-rate",
            str(self.sample_rate),
            "--chunk-duration",
            str(self.chunk_duration),
        ]

        if self.channels == 2:
            cmd.append("--stereo")
        if self.mute:
            cmd.append("--mute")

        if self.include_processes:
            cmd.extend(["--include-processes", *[str(pid) for pid in self.include_processes]])
        if self.exclude_processes:
            cmd.extend(["--exclude-processes", *[str(pid) for pid in self.exclude_processes]])

        if not os.path.exists(self.audiotee_bin):
            raise AudioSourceError(f"audiotee binary not found: {self.audiotee_bin}")

        LOG.info("Starting AudioTee source: %s", " ".join(cmd))
        self._proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            bufsize=0,
        )
        if not self._proc.stdout or not self._proc.stderr:
            raise AudioSourceError("failed to open audiotee pipes")

        self._selector = selectors.DefaultSelector()
        self._selector.register(self._proc.stdout, selectors.EVENT_READ)

        self._running = True
        self._stderr_thread = threading.Thread(target=self._consume_stderr, daemon=True)
        self._stderr_thread.start()

    def _consume_stderr(self) -> None:
        assert self._proc and self._proc.stderr
        for raw_line in iter(self._proc.stderr.readline, b""):
            line = raw_line.decode("utf-8", errors="replace").strip()
            if not line:
                continue
            if self.stderr_callback:
                self.stderr_callback(line)
            else:
                LOG.info("audiotee: %s", line)
            if not self._running:
                break

    def _read_exact(self, nbytes: int, timeout_sec: float) -> bytes | None:
        if not self._proc or not self._proc.stdout or not self._selector:
            return None

        fd = self._proc.stdout.fileno()
        deadline = time.monotonic() + timeout_sec
        data = bytearray()

        while len(data) < nbytes and self._running:
            remaining_timeout = max(0.0, deadline - time.monotonic())
            if remaining_timeout == 0.0:
                return None

            events = self._selector.select(remaining_timeout)
            if not events:
                return None

            chunk = os.read(fd, nbytes - len(data))
            if not chunk:
                return None
            data.extend(chunk)

        return bytes(data)

    def read_chunk(self, timeout_sec: float = 1.0) -> np.ndarray | None:
        if not self._running:
            return None
        if not self._proc or self._proc.poll() is not None:
            return None

        raw = self._read_exact(self.chunk_samples * self.channels * 2, timeout_sec)
        if raw is None:
            return None

        pcm = np.frombuffer(raw, dtype=np.int16).astype(np.float32)
        if self.channels == 2:
            pcm = pcm.reshape(-1, 2).mean(axis=1)

        pcm /= 32768.0
        return pcm

    def stop(self) -> None:
        self._running = False
        if self._selector:
            self._selector.close()
            self._selector = None

        if self._proc and self._proc.poll() is None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=2.0)
            except subprocess.TimeoutExpired:
                self._proc.kill()
                self._proc.wait(timeout=2.0)

        self._proc = None
