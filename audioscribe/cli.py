#!/usr/bin/env python3
"""AudioScribe CLI - Command-line interface for real-time transcription and speaker diarization.

This module provides the main CLI entry point for AudioScribe, offering commands to:
- Test audio capture (probe-audiotee)
- Test live transcription (transcribe-live)
- Run the full diarization pipeline (run-pipeline)
"""

from __future__ import annotations

import argparse
from dataclasses import asdict
import json
import logging
import sys

from audioscribe.config import PipelineConfig, load_pipeline_config


def setup_logging(verbose: bool) -> None:
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )


def apply_overrides(cfg: PipelineConfig, args: argparse.Namespace) -> None:
    if args.audiotee_bin:
        cfg.audio.audiotee_bin = args.audiotee_bin
    if args.whisper_bin:
        cfg.stt.whisper_bin = args.whisper_bin
    if args.model_path:
        cfg.stt.model_path = args.model_path
    if args.language:
        cfg.stt.language = args.language
    if args.segment_seconds:
        cfg.stt.segment_seconds = args.segment_seconds
    if args.sample_rate:
        cfg.audio.sample_rate = args.sample_rate
    if args.chunk_samples:
        cfg.audio.chunk_samples = args.chunk_samples
    if args.chunk_duration:
        cfg.audio.chunk_duration = args.chunk_duration
    if args.mode:
        cfg.diarization.mode = args.mode
    if args.use_tinydiarize:
        cfg.stt.use_tinydiarize = True


def run_probe(args: argparse.Namespace) -> int:
    from audioscribe.pipeline import MacOSPipeline

    cfg = load_pipeline_config(args.config)
    apply_overrides(cfg, args)
    pipeline = MacOSPipeline(cfg)
    stats = pipeline.probe_audio(args.duration)
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    return 0


def run_transcribe(args: argparse.Namespace) -> int:
    from audioscribe.pipeline import MacOSPipeline

    cfg = load_pipeline_config(args.config)
    apply_overrides(cfg, args)
    pipeline = MacOSPipeline(cfg)

    pipeline.start()
    emitted = 0
    try:
        import time

        started = time.monotonic()
        while True:
            if args.duration and (time.monotonic() - started) >= args.duration:
                break
            chunk = pipeline.audio_source.read_chunk(timeout_sec=1.0)
            if chunk is None:
                continue
            segments = pipeline.stt_backend.ingest(chunk)
            for seg in segments:
                print(json.dumps(asdict(seg), ensure_ascii=False), flush=True)
                emitted += 1

        for seg in pipeline.stt_backend.flush():
            print(json.dumps(asdict(seg), ensure_ascii=False), flush=True)
            emitted += 1

        if emitted == 0:
            logging.warning("No transcript segments emitted")
    finally:
        pipeline.stop()

    return 0


def run_pipeline(args: argparse.Namespace) -> int:
    from audioscribe.pipeline import MacOSPipeline

    cfg = load_pipeline_config(args.config)
    apply_overrides(cfg, args)
    pipeline = MacOSPipeline(cfg)

    def emit(event):
        print(json.dumps(event.to_dict(), ensure_ascii=False), flush=True)

    pipeline.run_for(duration_sec=args.duration, callback=emit)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="AudioScribe macOS pipeline CLI checkpoints")
    parser.add_argument("--config", help="Path to TOML config file")
    parser.add_argument("--audiotee-bin", help="Path to audiotee binary")
    parser.add_argument("--whisper-bin", help="Path to whisper-cli binary")
    parser.add_argument("--model-path", help="Path to ggml whisper model")
    parser.add_argument("--language", help="STT language")
    parser.add_argument("--segment-seconds", type=float, help="whisper segment size in seconds")
    parser.add_argument("--sample-rate", type=int, help="Audio sample rate")
    parser.add_argument("--chunk-samples", type=int, help="Samples per read")
    parser.add_argument("--chunk-duration", type=float, help="audiotee chunk duration")
    parser.add_argument("--mode", choices=["auto", "speaker_id", "turn_only"], help="diarization mode")
    parser.add_argument("--use-tinydiarize", action="store_true", help="Enable whisper tinydiarize mode")
    parser.add_argument("--verbose", action="store_true")

    subparsers = parser.add_subparsers(dest="command", required=True)

    p_probe = subparsers.add_parser("probe-audiotee", help="Checkpoint A: validate system-audio ingest")
    p_probe.add_argument("--duration", type=float, default=10.0)
    p_probe.set_defaults(func=run_probe)

    p_transcribe = subparsers.add_parser(
        "transcribe-live",
        help="Checkpoint B: live local STT events from system audio",
    )
    p_transcribe.add_argument("--duration", type=float, default=30.0)
    p_transcribe.set_defaults(func=run_transcribe)

    p_pipeline = subparsers.add_parser(
        "run-pipeline",
        help="Checkpoint C/D: end-to-end diarization JSON events",
    )
    p_pipeline.add_argument("--duration", type=float, default=30.0)
    p_pipeline.set_defaults(func=run_pipeline)

    return parser


def main(argv: list[str] | None = None) -> int:
    """Main entry point for AudioScribe CLI.

    Parses command-line arguments and dispatches to the appropriate subcommand
    (probe-audiotee, transcribe-live, or run-pipeline).

    Args:
        argv: Command-line arguments. If None, uses sys.argv.

    Returns:
        Exit code (0 for success, non-zero for errors)
    """
    parser = build_parser()
    args = parser.parse_args(argv)
    setup_logging(args.verbose)
    try:
        return int(args.func(args))
    except ModuleNotFoundError as exc:
        logging.error(
            "Missing dependency: %s. Install required packages first (for example: pip install -r requirements.txt).",
            exc,
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
