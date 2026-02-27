"""AudioScribe GUI - PyQt6 graphical interface for real-time transcription visualization.

This module provides the main GUI application for AudioScribe, featuring:
- Interactive timeline visualization of transcribed audio
- Speaker identification with color coding
- Real-time streaming transcription display
- Export functionality for saving transcripts
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import sys
import time

from PyQt6.QtCore import QThread, QTimer, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QPlainTextEdit,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from audioscribe.config import load_pipeline_config
from audioscribe.pipeline import MacOSPipeline

SPEAKER_COLORS = [
    "#ff6b6b",
    "#4ecdc4",
    "#ffd166",
    "#5e60ce",
    "#00bbf9",
    "#f15bb5",
    "#9b5de5",
    "#90be6d",
]


@dataclass(slots=True)
class UISegment:
    start_ms: int
    end_ms: int
    speaker_id: str
    text: str
    mode: str
    confidence: float


class TimelineWidget(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self._segments: list[UISegment] = []
        self._speaker_rows: dict[str, int] = {}
        self._pixels_per_sec = 90
        self._row_height = 52
        self._left_label_width = 160
        self.setMinimumHeight(360)
        self.setStyleSheet("background-color: #111213;")

    def clear(self) -> None:
        self._segments.clear()
        self._speaker_rows.clear()
        self.setMinimumWidth(900)
        self.update()

    def append_segment(self, seg: UISegment) -> None:
        if seg.speaker_id not in self._speaker_rows:
            self._speaker_rows[seg.speaker_id] = len(self._speaker_rows)
        self._segments.append(seg)
        self._update_size()
        self.update()

    def _update_size(self) -> None:
        if not self._segments:
            return
        max_end_sec = max(seg.end_ms for seg in self._segments) / 1000.0
        width = max(900, int(self._left_label_width + (max_end_sec + 5) * self._pixels_per_sec))
        rows = max(2, len(self._speaker_rows))
        self.setMinimumWidth(width)
        self.setMinimumHeight(max(360, rows * self._row_height + 50))

    def paintEvent(self, _event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("#111213"))

        if not self._segments:
            painter.setPen(QColor("#888"))
            painter.drawText(20, 30, "No events yet")
            return

        max_end_ms = max(seg.end_ms for seg in self._segments)
        max_end_sec = int(max_end_ms / 1000.0) + 1

        # Time grid
        painter.setPen(QPen(QColor("#2b2d31"), 1))
        for sec in range(0, max_end_sec + 10, 5):
            x = self._left_label_width + int(sec * self._pixels_per_sec)
            painter.drawLine(x, 0, x, self.height())
            painter.setPen(QColor("#6f737a"))
            painter.drawText(x + 4, 14, f"{sec}s")
            painter.setPen(QPen(QColor("#2b2d31"), 1))

        # Speaker rows + labels
        for speaker, row in self._speaker_rows.items():
            y = row * self._row_height + 30
            painter.setPen(QPen(QColor("#2b2d31"), 1))
            painter.drawLine(0, y + self._row_height - 6, self.width(), y + self._row_height - 6)
            painter.setPen(QColor("#cfd3da"))
            painter.drawText(12, y + 20, speaker)

        # Segments
        for seg in self._segments:
            row = self._speaker_rows[seg.speaker_id]
            y = row * self._row_height + 36
            x0 = self._left_label_width + int((seg.start_ms / 1000.0) * self._pixels_per_sec)
            x1 = self._left_label_width + int((seg.end_ms / 1000.0) * self._pixels_per_sec)
            if x1 <= x0:
                x1 = x0 + 2

            color = QColor(SPEAKER_COLORS[row % len(SPEAKER_COLORS)])
            color.setAlpha(180)
            painter.fillRect(x0, y, x1 - x0, self._row_height - 14, color)

            painter.setPen(QColor("#0f1115"))
            preview = seg.text[:42] + ("..." if len(seg.text) > 42 else "")
            painter.drawText(x0 + 4, y + 18, preview)


class PipelineWorker(QThread):
    event_ready = pyqtSignal(dict)
    status = pyqtSignal(str)
    failed = pyqtSignal(str)

    def __init__(self, config_path: str | None) -> None:
        super().__init__()
        self._config_path = config_path
        self._pipeline: MacOSPipeline | None = None
        self._stop_requested = False

    def run(self) -> None:
        try:
            cfg = load_pipeline_config(self._config_path)
            self._pipeline = MacOSPipeline(cfg)
            self.status.emit("Pipeline started")

            def on_event(event):
                self.event_ready.emit(event.to_dict())

            self._pipeline.run_for(duration_sec=None, callback=on_event)
            self.status.emit("Pipeline stopped")
        except Exception as exc:  # broad by design for UI surfacing
            self.failed.emit(str(exc))

    def stop(self) -> None:
        self._stop_requested = True
        if self._pipeline:
            self._pipeline.stop()


class MainWindow(QMainWindow):
    """Main application window for AudioScribe GUI.

    Provides controls for starting/stopping recording, displays a real-time
    timeline of transcribed speech with speaker identification, and shows
    a text log of all transcription events.
    """

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("AudioScribe Timeline (AudioTee + whisper.cpp)")
        self.resize(1400, 920)

        self.worker: PipelineWorker | None = None
        self.started_at = 0.0

        root = QWidget()
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)

        self.status_label = QLabel("Ready")
        layout.addWidget(self.status_label)

        btn_row = QHBoxLayout()
        self.start_btn = QPushButton("Start")
        self.start_btn.clicked.connect(self._toggle)
        btn_row.addWidget(self.start_btn)

        self.clear_btn = QPushButton("Clear")
        self.clear_btn.clicked.connect(self._clear)
        btn_row.addWidget(self.clear_btn)
        btn_row.addStretch()
        layout.addLayout(btn_row)

        self.scroll = QScrollArea()
        self.timeline = TimelineWidget()
        self.scroll.setWidget(self.timeline)
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        layout.addWidget(self.scroll, stretch=2)

        self.transcript = QPlainTextEdit()
        self.transcript.setReadOnly(True)
        self.transcript.setPlaceholderText("Transcript and diarization events")
        layout.addWidget(self.transcript, stretch=1)

        self._auto_scroll_timer = QTimer(self)
        self._auto_scroll_timer.timeout.connect(self._auto_scroll)
        self._auto_scroll_timer.start(1500)

        self.setStyleSheet("""
            QMainWindow, QWidget { background: #1a1c1f; color: #d2d6db; }
            QPushButton { background: #2f343c; border: 1px solid #4a5058; padding: 8px 14px; }
            QPushButton:hover { background: #3a4049; }
            QPlainTextEdit { background: #101214; border: 1px solid #3a3f47; font-family: Menlo, monospace; }
            QLabel { font-size: 14px; }
            """)

    def _clear(self) -> None:
        self.timeline.clear()
        self.transcript.clear()

    def _toggle(self) -> None:
        if not self.worker:
            self._start_worker()
        else:
            self._stop_worker()

    def _start_worker(self) -> None:
        self.worker = PipelineWorker("config/audioscribe.toml")
        self.worker.event_ready.connect(self._on_event)
        self.worker.status.connect(self._on_status)
        self.worker.failed.connect(self._on_failed)
        self.worker.finished.connect(self._on_finished)
        self.worker.start()
        self.started_at = time.monotonic()
        self.start_btn.setText("Stop")
        self.status_label.setText("Starting pipeline...")

    def _stop_worker(self) -> None:
        if not self.worker:
            return
        self.status_label.setText("Stopping pipeline...")
        self.worker.stop()

    def _on_status(self, msg: str) -> None:
        self.status_label.setText(msg)

    def _on_failed(self, msg: str) -> None:
        self.status_label.setText(f"Error: {msg}")
        QMessageBox.critical(self, "Pipeline error", msg)

    def _on_finished(self) -> None:
        self.worker = None
        self.start_btn.setText("Start")

    def _on_event(self, event: dict) -> None:
        seg = UISegment(
            start_ms=int(event.get("start_ms", 0)),
            end_ms=int(event.get("end_ms", 0)),
            speaker_id=str(event.get("speaker_id", "unknown")),
            text=str(event.get("text", "")),
            mode=str(event.get("mode", "")),
            confidence=float(event.get("confidence", 0.0)),
        )
        self.timeline.append_segment(seg)

        line = json.dumps(event, ensure_ascii=False)
        self.transcript.appendPlainText(line)
        self.transcript.verticalScrollBar().setValue(self.transcript.verticalScrollBar().maximum())

    def _auto_scroll(self) -> None:
        if self.worker:
            bar = self.scroll.horizontalScrollBar()
            bar.setValue(bar.maximum())

    def closeEvent(self, event) -> None:  # noqa: N802
        if self.worker:
            self.worker.stop()
            self.worker.wait(2000)
        super().closeEvent(event)


def main() -> None:
    """Main entry point for AudioScribe GUI application.

    Initializes the Qt application, creates and shows the main window.
    """
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
