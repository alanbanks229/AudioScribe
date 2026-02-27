"""Tests for AudioScribe CLI interface."""

import pytest
from audioscribe.cli import build_parser, main


def test_cli_parser_creation():
    """Test that CLI parser can be created successfully."""
    parser = build_parser()
    assert parser is not None


def test_cli_help_option():
    """Test that --help flag works."""
    parser = build_parser()
    with pytest.raises(SystemExit) as exc_info:
        parser.parse_args(["--help"])
    assert exc_info.value.code == 0


def test_cli_probe_command():
    """Test that probe-audiotee subcommand is recognized."""
    parser = build_parser()
    args = parser.parse_args(["probe-audiotee", "--duration", "5"])
    assert args.duration == 5.0


def test_cli_transcribe_command():
    """Test that transcribe-live subcommand is recognized."""
    parser = build_parser()
    args = parser.parse_args(["transcribe-live", "--duration", "10"])
    assert args.duration == 10.0


def test_cli_pipeline_command():
    """Test that run-pipeline subcommand is recognized."""
    parser = build_parser()
    args = parser.parse_args(["run-pipeline", "--duration", "30"])
    assert args.duration == 30.0


def test_cli_config_flag():
    """Test that --config flag is parsed correctly."""
    parser = build_parser()
    args = parser.parse_args(["--config", "/path/to/config.toml", "probe-audiotee"])
    assert args.config == "/path/to/config.toml"


def test_cli_verbose_flag():
    """Test that --verbose flag is parsed correctly."""
    parser = build_parser()
    args = parser.parse_args(["--verbose", "probe-audiotee"])
    assert args.verbose is True


def test_cli_invalid_command():
    """Test that invalid command causes error."""
    parser = build_parser()
    with pytest.raises(SystemExit):
        parser.parse_args(["invalid-command"])


def test_main_with_help():
    """Test that main --help exits with code 0."""
    # --help causes SystemExit with code 0
    with pytest.raises(SystemExit) as exc_info:
        main(["--help"])
    assert exc_info.value.code == 0
