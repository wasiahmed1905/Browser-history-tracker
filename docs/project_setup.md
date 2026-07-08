# Phase 3: Project Setup

## Step 1: Goal

Phase 3 creates the initial Python project foundation for the browser history tracking utility.

This phase is needed because later implementation phases require a real package layout, configuration loading, logging setup, development metadata, test structure, and clear local setup instructions.

This phase fits into the overall system by turning the Phase 2 architecture into an importable Python project without implementing browser history reading, monitoring, storage, duplicate detection, or analytics yet.

## Step 2: System Design

### Inputs

- Phase 1 requirements from `docs/requirements.md`.
- Phase 2 architecture from `docs/architecture.md`.
- Existing root `Utility.py` file.
- Current workspace Git repository.
- Local Python environment.

### Outputs

- Python package using a `src` layout.
- Project metadata in `pyproject.toml`.
- Development requirements in `requirements-dev.txt`.
- Example JSON configuration in `config.example.json`.
- Logging configuration module.
- Configuration loading module.
- Core domain model module.
- Thin compatibility entrypoint in `Utility.py`.
- Initial pytest test layout and baseline tests.
- README setup instructions.

### Internal Workflow

```text
Project root
  |
  v
Package metadata
  |
  v
src/browser_history_tracker package
  |
  v
Config + logging foundation
  |
  v
CLI status command
  |
  v
Pytest baseline tests
  |
  v
README and setup documentation
```

### Dependencies

Runtime dependencies:

- Python 3.11 or newer.
- Python standard library only for Phase 3.

Development dependencies:

- `pytest`
- `pytest-cov`
- `ruff`
- `mypy`

The development dependencies are declared as optional project dependencies in `pyproject.toml` and referenced from `requirements-dev.txt`.

### Algorithms

No browser-history algorithms are implemented in Phase 3.

Setup-level logic added in this phase:

- Configuration loading:
  - Load defaults when no config path is provided.
  - Read JSON when a config path is provided.
  - Validate positive integer fields.
  - Normalize browser names.
  - Resolve path-like fields into `Path` objects.
- Logging setup:
  - Create configured directories.
  - Attach console logging.
  - Attach rotating file logging.
  - Return the package logger.

### Complexity

Configuration loading:

- Time complexity: O(K), where K is the number of configuration keys.
- Space complexity: O(K).

Logging setup:

- Time complexity: O(1).
- Space complexity: O(1).

CLI status command:

- Time complexity: O(1).
- Space complexity: O(1).

### Memory Optimization Strategy

Phase 3 does not process browser records.

Memory discipline established in this phase:

- Configuration is represented by a small immutable dataclass.
- Logging uses rotating files to prevent unbounded log growth.
- Future data-heavy modules are kept out of setup code.
- The `src` layout keeps import boundaries explicit and testable.

## Step 3: Implementation Plan

### Task 1: Create Project Metadata

- Objective: Define packaging, Python version, CLI script, and development tool settings.
- Expected input: Phase 2 folder structure.
- Expected output: `pyproject.toml` and `requirements-dev.txt`.
- Files created or modified: `pyproject.toml`, `requirements-dev.txt`.

### Task 2: Create Package Layout

- Objective: Create the package and subsystem directories described in Phase 2.
- Expected input: Architecture document.
- Expected output: `src/browser_history_tracker` package with subsystem packages.
- Files created or modified: package `__init__.py` files.

### Task 3: Add Configuration Module

- Objective: Provide validated configuration defaults and JSON loading.
- Expected input: Configuration requirements from Phase 1.
- Expected output: `AppConfig`, `load_config`, and `config.example.json`.
- Files created or modified: `src/browser_history_tracker/config.py`, `config.example.json`.

### Task 4: Add Logging Module

- Objective: Provide reusable package logging with console and rotating file handlers.
- Expected input: Observability and privacy requirements.
- Expected output: `configure_logging` and `get_logger`.
- Files created or modified: `src/browser_history_tracker/logging_config.py`.

### Task 5: Add CLI Foundation

- Objective: Provide a working entrypoint and status command.
- Expected input: Phase 2 CLI boundary.
- Expected output: Package CLI and root compatibility entrypoint.
- Files created or modified: `src/browser_history_tracker/cli.py`, `src/browser_history_tracker/__main__.py`, `Utility.py`.

### Task 6: Add Baseline Tests

- Objective: Verify setup-level behavior.
- Expected input: Configuration, logging, and CLI modules.
- Expected output: pytest tests for config, logging, and CLI.
- Files created or modified: `tests/`.

### Task 7: Update Documentation

- Objective: Document setup, usage, testing, and current phase status.
- Expected input: Files created in this phase.
- Expected output: README updates and this phase document.
- Files created or modified: `README.md`, `docs/project_setup.md`.

## Step 4: Code

Runtime setup code added in this phase:

- `Utility.py`: compatibility entrypoint that forwards to the package CLI.
- `src/browser_history_tracker/__init__.py`: package version.
- `src/browser_history_tracker/__main__.py`: module execution entrypoint.
- `src/browser_history_tracker/cli.py`: top-level parser and `status` command.
- `src/browser_history_tracker/config.py`: immutable application configuration and JSON loader.
- `src/browser_history_tracker/logging_config.py`: console and rotating file logging setup.
- `src/browser_history_tracker/models.py`: core domain dataclasses for later phases.
- `src/browser_history_tracker/errors.py`: base application exceptions.
- Package marker files for browser, ingestion, monitoring, storage, dedupe, and analytics modules.

Project setup files added:

- `.gitignore`
- `pyproject.toml`
- `requirements-dev.txt`
- `config.example.json`

Test files added:

- `tests/conftest.py`
- `tests/unit/test_config.py`
- `tests/unit/test_logging_config.py`
- `tests/unit/test_cli.py`
- `tests/integration/.gitkeep`
- `tests/fixtures/.gitkeep`

## Step 5: Code Explanation

### `Utility.py`

Keeps the existing root file useful as a compatibility entrypoint. It temporarily adds `src` to `sys.path` so `python Utility.py` can work before the package is installed in editable mode.

### `cli.py`

Defines the command-line interface. Phase 3 includes only a `status` command because import, monitor, storage, and analytics commands belong to later phases.

### `config.py`

Defines `AppConfig`, a frozen dataclass containing paths, batch size, polling interval, log level, and enabled browsers.

Important functions:

- `default_app_data_dir`: chooses `%LOCALAPPDATA%\BrowserHistoryTracker` on Windows when available, otherwise `~/.browser_history_tracker`.
- `AppConfig.defaults`: builds default local-first settings.
- `AppConfig.from_mapping`: applies JSON overrides with validation.
- `load_config`: loads JSON configuration or returns defaults.
- `ensure_directories`: creates configured local directories.

### `logging_config.py`

Configures package logging with:

- Console output.
- Rotating file output.
- A dedicated package logger named `browser_history_tracker`.

Rotating logs avoid unbounded file growth during long-running monitoring.

### `models.py`

Adds lightweight dataclasses that later phases can build around:

- `BrowserProfile`
- `HistoryRecord`
- `ImportCursor`
- `ImportSummary`

These classes are intentionally data-only for now.

### Tests

The tests verify:

- Defaults are generated correctly.
- JSON configuration overrides defaults.
- Invalid positive integer settings fail fast.
- Logging creates a log file.
- CLI help/status foundation returns successfully.

## Step 6: Testing

Automated tests were added using pytest style.

Expected command after Python and development dependencies are available:

```bash
python -m pytest
```

Additional validation commands:

```bash
python -m compileall src Utility.py
python -m browser_history_tracker status
python Utility.py status
```

Current environment note:

- `python` resolves to the Microsoft Store launcher path in this sandbox.
- Launching it currently fails with: `A specified logon session does not exist`.
- `py` is not available.

Because of that local launcher issue, test execution and virtual environment creation could not be completed in this run.

## Step 7: Optimization

Optimization decisions made in Phase 3:

- Runtime dependencies remain standard-library only.
- Logging uses `RotatingFileHandler`.
- Configuration is immutable after creation.
- The CLI does not import heavy future modules at startup.
- The root entrypoint stays thin and delegates to the package.

Potential improvements for later phases:

- Add structured JSON logging if operational needs grow.
- Add environment variable overrides for deployment convenience.
- Add `ruff` and `mypy` CI checks once CI exists.
- Add a lock file if dependency management moves to a tool such as uv or Poetry.

## Step 8: Git

Current branch observed from this sandbox:

```bash
feature/requirements-analysis
```

Suggested branch name:

```bash
feature/project-setup
```

Suggested commands:

```bash
git checkout -b feature/project-setup
git add .gitignore Utility.py README.md config.example.json pyproject.toml requirements-dev.txt docs/project_setup.md src tests
git commit -m "Set up Python project foundation"
```

If Git reports dubious ownership in this sandbox, use a one-command override for inspection:

```bash
git -c safe.directory=E:/Z-TASKS status --short
```

Suggested merge strategy:

- Review setup files and baseline package structure.
- Merge into `main` before Phase 4 browser reader implementation.
- Keep Phase 4 on a separate feature branch.

## Step 9: Documentation

README updates made in this phase:

- Current phase changed to Phase 3.
- Setup instructions added.
- Configuration example documented.
- CLI status command documented.
- Test commands documented.
- Python launcher limitation documented.
- Next phase changed to Browser History Reader.

## Step 10: Validation

### Requirement Satisfaction

Phase 3 satisfies the requested setup outputs:

- Python project structure exists.
- Virtual environment instructions are documented.
- Configuration module exists.
- Logging module exists.
- Requirements files exist.
- Initial Git repository is present.
- Initial pytest test structure exists.

### Production Readiness

The setup foundation is production-oriented but the application is not production-ready yet.

Browser reading, monitoring, storage, duplicate detection, analytics, and performance validation remain for later phases.

### Memory Usage

Phase 3 runtime memory usage is minimal and constant.

No browser data is read or retained.

### Remaining Issues

- Local Python launcher is not executable in this sandbox, so tests and venv creation could not be run.
- Phase 4 must implement Chromium history reading.
- Phase 5 must implement real-time monitoring.
- Phase 6 must implement durable storage.
- The Git branch should be switched to `feature/project-setup` before committing this phase if preserving one branch per phase.

