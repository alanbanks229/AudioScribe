# AudioScribe Pre-Production Code Review Report

Date: 2026-02-27  
Reviewer: Codex (senior Python pre-production audit)  
Scope: Full repository (`audioscribe/`, `tests/`, `scripts/`, `docs/`, `config/`, root project files)

## Review Basis
- Anchors reviewed:
  - `pyproject.toml`
  - `requirements.txt`
  - `README.md`
  - `LICENSE`
  - `audioscribe/config.py`
  - `audioscribe/cli.py`
  - `docs/installation.md`
- Excluded from noise-focused judgments: `venv/`, `external/`, `__pycache__/`, build/dist artifacts.

## Environment And Toolchain
- Isolated review env created: `/tmp/audioscribe_preprod_review_venv` (Python 3.13.3, pip 25.0.1).
- Attempted install command:
  - `pip install -e '.[dev]' mypy pep8-naming interrogate pipdeptree pip-audit`
- Result:
  - Failed due unavailable package index/network resolution (`Failed to establish a new connection`, `No matching distribution found`).
- Locally available fallback tools:
  - `black 25.1.0` (via `/Users/alanbanks/.pyenv/versions/open-webui/bin/black`)
  - `pytest 8.3.5` (same environment)
  - Python AST/static checks and `compileall`

## Tool Execution Summary
- Executed successfully:
  - `black --check audioscribe tests scripts` (failed check with actionable output)
  - `pytest -q tests` (1 passed)
  - `python -m compileall audioscribe tests scripts` (pass)
  - custom static checks for imports, docstrings, annotations, and dependency mapping
- Not executable in this environment:
  - `flake8`, `pep8-naming`, `mypy`, `interrogate`, `pipdeptree`, `pip-audit`
- Partially blocked by network:
  - `pip list --outdated` (index lookup retries failed)

## Findings (Severity-First)

### F-001
- ID: `F-001`
- Severity (P0-P3): `P1`
- Criterion: `Dependencies / Compatibility`
- Evidence (file:line): `pyproject.toml:11`, `pyproject.toml:22`, `audioscribe/config.py:5`, `README.md:23`
- Impact: Project claims Python 3.10 support but imports `tomllib` (stdlib in 3.11+). On Python 3.10, config loading fails at import time, breaking CLI/GUI startup and violating published support claims.
- Recommendation: Either raise minimum Python to 3.11 in metadata/docs, or add a compatibility fallback (`tomllib` with `tomli` backport + conditional dependency marker for `<3.11`).
- Effort: `S`

### F-002
- ID: `F-002`
- Severity (P0-P3): `P1`
- Criterion: `Documentation / Structure & Layout`
- Evidence (file:line): `docs/installation.md:145`, `docs/configuration.md:393`, `docs/troubleshooting.md:409`, `docs/architecture.md:260`, `docs/portability.md:231` and missing directory (`apps/` does not exist)
- Impact: Multiple docs instruct commands against non-existent paths (`python apps/cli.py`, `python apps/gui.py`), leading to immediate user failure in installation/troubleshooting flows.
- Recommendation: Replace stale path-based commands with current supported entry points (`audioscribe-cli`, `audioscribe-gui`) or `python -m audioscribe.cli` / `python -m audioscribe.gui`; update architecture doc file references accordingly.
- Effort: `M`

### F-003
- ID: `F-003`
- Severity (P0-P3): `P1`
- Criterion: `Documentation / Dependencies / Release Metadata`
- Evidence (file:line): `pyproject.toml:47`, `pyproject.toml:48`, `pyproject.toml:49`, `pyproject.toml:50`, `scripts/setup_dependencies.sh:36`, `README.md:48`
- Impact: Repository URLs and setup references still use `yourusername` placeholders, and dependency setup script clones `https://github.com/yourusername/audio-diarization.git`. This can break onboarding and pre-production reproducibility.
- Recommendation: Replace placeholders with canonical project/repo URLs and verified dependency origins; fail fast in script if unresolved placeholder remains.
- Effort: `S`

### F-004
- ID: `F-004`
- Severity (P0-P3): `P1`
- Criterion: `Code Quality & Style / Structure`
- Evidence (file:line): `audioscribe/config.py:8`, `audioscribe/config.py:11`, `audioscribe/config.py:12`, `scripts/test_audio.py:11`, `config/audioscribe.toml:3`
- Impact: Runtime defaults and scripts contain machine-specific absolute paths (`/Users/alanbanks/...`). This undermines portability and causes immediate failures on any other machine unless manually overridden everywhere.
- Recommendation: Default to relative/project-resolved paths or explicit required config values; keep user-specific paths only in local untracked configs.
- Effort: `M`

### F-005
- ID: `F-005`
- Severity (P0-P3): `P2`
- Criterion: `Code Quality & Style`
- Evidence (file:line): `black --check` output (9 files would be reformatted), including `audioscribe/cli.py`, `audioscribe/config.py`, `audioscribe/diarization.py`, `audioscribe/gui.py`, `audioscribe/pipeline.py`, `audioscribe/stt_whispercpp.py`, `scripts/test_audio.py`, `tests/conftest.py`, `tests/test_config.py`
- Impact: Strict style gate currently fails; formatting drift increases review friction and can mask substantive diffs.
- Recommendation: Run formatter and enforce in CI (pre-commit or CI check) before release.
- Effort: `S`

### F-006
- ID: `F-006`
- Severity (P0-P3): `P2`
- Criterion: `Code Quality & Style`
- Evidence (file:line): `pyproject.toml:64`, `.flake8:2`, `.flake8:3`
- Impact: Formatting/lint policy is internally inconsistent (`black` line length 120, `flake8` line length 100 while `E501` is ignored). This weakens the strict gate and creates ambiguous expectations.
- Recommendation: Unify style policy (commonly set both to 88/100/120 consistently) and remove contradictory lint settings.
- Effort: `S`

### F-007
- ID: `F-007`
- Severity (P0-P3): `P2`
- Criterion: `Documentation`
- Evidence (file:line): static docstring scan on `audioscribe/*.py` -> `missing_docstrings=33` of `34` top-level defs/classes; examples include `audioscribe/cli.py:13`, `audioscribe/pipeline.py:21`, `audioscribe/stt_whispercpp.py:34`
- Impact: API/behavior intent is mostly undocumented in production modules, increasing maintenance and onboarding cost.
- Recommendation: Add concise docstrings for module-level classes/functions first in public workflow paths (`cli`, `pipeline`, `config`, `audio_sources`).
- Effort: `M`

### F-008
- ID: `F-008`
- Severity (P0-P3): `P2`
- Criterion: `Testing / Pre-production Readiness`
- Evidence (file:line): only one test discovered (`tests/test_config.py:5`), `pytest` result: 1 collected, 1 passed
- Impact: Critical flows (CLI argument handling, pipeline orchestration, diarization mode selection, subprocess error paths) are untested, increasing regression risk near release.
- Recommendation: Add targeted unit tests for config validation, CLI command dispatch, diarization mode behavior, and subprocess failure handling.
- Effort: `M`

## Additional Observations (No Finding)
- Top-level required files are present: `README.md`, `LICENSE`, `pyproject.toml`.
- Package structure is coherent as flat-layout package (`audioscribe/`) with `__init__.py`; tests package also has `__init__.py`.
- Declared runtime dependencies are internally consistent between `pyproject.toml` and `requirements.txt` (`numpy`, `PyQt6`).
- Import scan detected third-party usage: `PyQt6`, `numpy`, optional `mlx`, and `pytest` in tests.

## Scenario Outcomes
1. Structure scenario: `PARTIAL PASS` (required top-level files/package layout present; documentation path accuracy issues remain).
2. Style scenario: `FAIL` (`black --check` failed; flake8 gate not executable in environment).
3. Typing scenario: `PARTIAL` (annotation spot-check shows only limited gaps; `mypy` not executable, so full strict typing gate is unverified).
4. Dependency scenario: `PARTIAL` (declared-vs-import mapping reviewed; outdated and vulnerability checks blocked by network/tool availability).
5. Documentation scenario: `FAIL` (multiple stale command paths and behavior mismatches).
6. Compatibility scenario: `FAIL` (Python version support claim conflicts with `tomllib` usage).

## Quick Wins
1. Fix Python compatibility claim vs implementation (`tomllib`/`tomli`) and sync docs.
2. Replace all `apps/*.py` references with supported CLI/module invocation.
3. Remove placeholder URLs/clone targets (`yourusername`) from metadata/docs/scripts.
4. Normalize formatter/linter policy and enforce in CI.
5. Convert hardcoded absolute runtime defaults to configurable/project-relative values.

## Residual Risk Due Environment Limits
- Vulnerability scan (`pip-audit`) and dependency tree/outdated analysis could not be completed because required tools were unavailable and network access failed for installation/index lookup.
- Full lint/type/doc tooling (`flake8`/`pep8-naming`/`mypy`/`interrogate`) could not be executed in this run.

## Release Gate Decision
Decision: `NO-GO`

Rationale: Unresolved `P1` findings (compatibility contract mismatch, stale/misleading operational docs, placeholder release metadata/setup references, and machine-specific runtime defaults) block pre-production readiness under the agreed strict gate.
