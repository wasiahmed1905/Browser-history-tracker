# Browser History Tracking Utility

Production-oriented Python utility for importing, monitoring, storing, and analyzing browser history from Chromium-based browsers.

This project is being developed iteratively. The current completed phase is:

```text
Phase 3: Project Setup
```

## Intended Capabilities

- Read historical browsing data from Google Chrome and Microsoft Edge.
- Support multiple browser profiles.
- Capture new browsing activity over time.
- Store records in a searchable SQLite database.
- Write a human-readable text history file.
- Prevent duplicate entries across imports and restarts.
- Process large history datasets with bounded memory usage.
- Provide future analytics, exports, dashboards, and machine learning extensions.

## Current Status

Project documentation is available in:

- [docs/requirements.md](docs/requirements.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/project_setup.md](docs/project_setup.md)

The project now has a Python package foundation, configuration loading, logging setup, a CLI status command, and baseline pytest tests. Browser history reading starts in Phase 4.

## Privacy Notice

Browsing history is sensitive local data. The initial product is intended to be local-first. Future implementation phases must avoid unnecessary network access, avoid logging sensitive URLs by default, and document all storage locations clearly.

## Development Phases

1. Requirements Analysis - complete.
2. System Architecture - complete.
3. Project Setup - complete.
4. Browser History Reader - next.
5. Real-Time Monitor.
6. Storage Layer.
7. Duplicate Detection.
8. Analytics.
9. Performance Optimization.
10. Testing.
11. Documentation.
12. Future Improvements.

## Setup

Python 3.11 or newer is required.

Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Install development dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

Run the CLI status command:

```bash
python -m browser_history_tracker status
```

Or use the compatibility entrypoint:

```bash
python Utility.py status
```

## Configuration

An example configuration file is available at:

- [config.example.json](config.example.json)

Use it with:

```bash
python -m browser_history_tracker --config config.example.json status
```

## Testing

Run the baseline tests with:

```bash
python -m pytest
```

Static validation commands:

```bash
python -m compileall src Utility.py
python -m pytest
```

Note: in the current sandbox, `python` resolves to the Microsoft Store launcher and fails to start with a Windows logon-session error. The setup files and tests are present, but execution requires a working Python 3.11+ installation.

## Next Step

Phase 4 should implement the browser history reader:

- Read Chromium SQLite history databases.
- Parse Chromium timestamps.
- Detect Chrome and Edge profiles.
- Handle locked browser databases by copying them.
- Stream records efficiently in batches.
