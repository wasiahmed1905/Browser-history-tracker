# Phase 2: System Architecture

## Step 1: Goal

Phase 2 converts the Phase 1 requirements into a concrete architecture for the browser history tracking utility.

This module is needed because later phases will create code, tests, storage schemas, monitoring loops, and analytics. The architecture defines where each responsibility belongs so the implementation can stay modular, memory-efficient, and extensible.

This phase fits into the overall system by creating the blueprint for Phase 3 project setup and all later implementation phases.

## Step 2: System Design

### Inputs

- Phase 1 requirements from `docs/requirements.md`.
- Target browser family: Chromium-based browsers.
- Initial supported browsers: Google Chrome and Microsoft Edge.
- Initial operating system target: Windows.
- Production goals: local-first, scalable, testable, and extensible.

### Outputs

- High-level architecture.
- Low-level architecture.
- Component diagram.
- Data flow diagram.
- Class diagram.
- Proposed folder structure.
- Initial storage model.
- Testing and validation strategy.

### High-Level Architecture

The application uses a layered, pipeline-oriented architecture.

```text
+-------------------+
| CLI / Entrypoints  |
+---------+---------+
          |
          v
+-------------------+
| Application Layer  |
| import, monitor,   |
| analytics services |
+---------+---------+
          |
          v
+-------------------+      +---------------------+
| Domain Layer       |<---->| Configuration/Logs  |
| records, profiles, |      | settings, logging   |
| cursors, contracts |
+---------+---------+
          |
          v
+-------------------+      +---------------------+
| Infrastructure     |----->| Local File System   |
| browser readers,   |      | browser SQLite DBs  |
| storage adapters   |      | output files        |
+-------------------+      +---------------------+
```

Primary architectural style:

- Hexagonal boundaries for core application logic.
- Streaming ingestion pipeline for large datasets.
- Repository pattern for durable storage.
- Strategy pattern for deduplication.
- Adapter pattern for browser-specific readers and output sinks.

### Low-Level Architecture

The runtime flow is split into these subsystems:

1. Configuration subsystem loads paths, batch sizes, polling intervals, and logging settings.
2. Browser discovery subsystem finds supported browsers and profiles.
3. Snapshot subsystem copies live browser history databases to temporary readable files.
4. History reader subsystem streams records from copied SQLite databases.
5. Ingestion subsystem normalizes records and sends them to storage.
6. Duplicate detection subsystem prevents repeated records.
7. Storage subsystem writes to the application SQLite database and text output.
8. Monitor subsystem polls for new browser records and advances durable cursors.
9. Analytics subsystem queries the application database.
10. CLI subsystem exposes user commands.

### Component Diagram

```mermaid
flowchart TD
    CLI[CLI Entrypoint] --> Config[Configuration]
    CLI --> ImportService[History Import Service]
    CLI --> MonitorService[Polling Monitor Service]
    CLI --> AnalyticsService[Analytics Service]

    Config --> BrowserDiscovery[Browser/Profile Discovery]
    ImportService --> BrowserDiscovery
    MonitorService --> BrowserDiscovery

    BrowserDiscovery --> Snapshotter[History DB Snapshotter]
    Snapshotter --> Reader[Chromium History Reader]
    Reader --> Normalizer[Record Normalizer]
    Normalizer --> Deduper[Duplicate Detector]

    Deduper --> SQLiteStore[SQLite Repository]
    Deduper --> TextStore[Text History Writer]
    SQLiteStore --> AnalyticsService
    SQLiteStore --> CursorStore[Import Cursor Store]
    MonitorService --> CursorStore
```

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant Discovery
    participant Snapshotter
    participant Reader
    participant Ingestion
    participant Storage

    User->>CLI: Run import or monitor command
    CLI->>Discovery: Resolve browser profiles
    Discovery-->>CLI: BrowserProfile list
    loop Each profile
        CLI->>Snapshotter: Copy History database
        Snapshotter-->>Reader: Temporary SQLite path
        Reader-->>Ingestion: Stream HistoryRecord batches
        Ingestion->>Storage: Insert unique records
        Storage-->>Ingestion: Insert counts and skipped duplicates
    end
    CLI-->>User: Summary and log location
```

### Class Diagram

```mermaid
classDiagram
    class AppConfig {
        +Path app_data_dir
        +Path database_path
        +Path text_output_path
        +int batch_size
        +int polling_interval_seconds
        +str log_level
    }

    class BrowserProfile {
        +str browser_name
        +str profile_name
        +Path profile_path
        +Path history_path
    }

    class HistoryRecord {
        +str browser_name
        +str profile_name
        +str url
        +str title
        +datetime visited_at
        +int visit_count
        +str source_id
        +str dedupe_key
    }

    class BrowserProfileDiscovery {
        +discover_profiles() Iterable~BrowserProfile~
    }

    class HistoryDatabaseSnapshotter {
        +snapshot(profile) Path
    }

    class ChromiumHistoryReader {
        +read(profile, batch_size) Iterator~HistoryRecord~
        +read_since(profile, cursor, batch_size) Iterator~HistoryRecord~
    }

    class HistoryIngestionService {
        +import_all() ImportSummary
        +import_profiles(profiles) ImportSummary
    }

    class DuplicateDetector {
        +make_key(record) str
        +is_duplicate(record) bool
    }

    class HistoryRepository {
        +insert_batch(records) InsertSummary
        +search(query) Iterable~HistoryRecord~
        +get_cursor(profile) ImportCursor
        +save_cursor(profile, cursor) None
    }

    class TextHistoryWriter {
        +write_batch(records) None
    }

    class PollingHistoryMonitor {
        +run_forever() None
        +poll_once() ImportSummary
    }

    class AnalyticsService {
        +most_visited(limit) list
        +daily_activity() list
        +hourly_activity() list
        +domain_statistics() list
    }

    AppConfig --> BrowserProfileDiscovery
    BrowserProfileDiscovery --> BrowserProfile
    ChromiumHistoryReader --> HistoryRecord
    HistoryIngestionService --> ChromiumHistoryReader
    HistoryIngestionService --> HistoryRepository
    HistoryIngestionService --> TextHistoryWriter
    HistoryIngestionService --> DuplicateDetector
    PollingHistoryMonitor --> HistoryIngestionService
    AnalyticsService --> HistoryRepository
```

### Internal Workflow

```text
Load configuration
  |
  v
Configure logging
  |
  v
Discover supported browser profiles
  |
  v
For each profile:
  copy browser History database
  stream rows from copied SQLite database
  convert timestamps
  normalize into HistoryRecord objects
  generate dedupe key
  insert unique records into app SQLite database
  append unique records to text output
  update durable cursor
  remove temporary copy
  |
  v
Return import or monitor summary
```

### Dependencies

Initial standard library dependencies:

- `argparse` for CLI.
- `contextlib` for resource handling.
- `dataclasses` for domain models.
- `datetime` for timestamp conversion.
- `hashlib` for dedupe keys.
- `json` for configuration and export.
- `logging` for observability.
- `pathlib` for filesystem paths.
- `shutil` for safe database copying.
- `sqlite3` for browser and application databases.
- `tempfile` for temporary browser database snapshots.
- `time` for polling.
- `typing` for protocols and type hints.
- `urllib.parse` for domain extraction.

Initial development dependencies:

- `pytest` for tests.
- Optional in later phases: `ruff`, `mypy`, `pytest-cov`.

### Algorithms

#### Historical Import

1. Discover all configured browser profiles.
2. For each profile, copy the browser `History` database to a temporary path.
3. Query required Chromium tables using a streaming cursor.
4. Convert each row into `HistoryRecord`.
5. Process records in bounded batches.
6. Insert unique records into storage.
7. Append unique records to text output.
8. Save cursor progress.

Time complexity: O(N), where N is the number of source history rows.

Space complexity: O(B), where B is the configured batch size.

#### Real-Time Polling

1. Load last cursor for each profile.
2. Copy browser history database.
3. Read only records newer than the cursor.
4. Store unique records.
5. Advance cursor after successful storage.
6. Sleep for configured polling interval.

Time complexity per poll: O(M), where M is the number of new or changed rows since the cursor.

Space complexity per poll: O(B).

#### Duplicate Detection

1. Build a stable normalized key from source fields.
2. Hash the key using SHA-256.
3. Use a unique index in the application SQLite database to enforce durability.
4. Optionally use a small bounded in-memory cache for same-run duplicate reduction.

Average lookup target: O(1) through indexed storage.

#### Timestamp Conversion

Chromium timestamps are stored as microseconds since 1601-01-01 UTC.

Conversion strategy:

```text
python_datetime_utc = 1601-01-01 UTC + timedelta(microseconds=chromium_value)
```

The implementation should preserve UTC internally and format local time only at presentation boundaries.

### Memory Optimization Strategy

- Use iterators for browser readers.
- Use `fetchmany(batch_size)` rather than `fetchall()`.
- Keep source database snapshots on disk rather than memory.
- Store duplicate state in SQLite unique indexes.
- Use bounded optional caches only as performance accelerators.
- Write text output with buffered batch writes.
- Stream JSON export rather than building one large list.
- Return aggregate summaries instead of retaining all processed records.

## Proposed Storage Model

### Application SQLite Tables

```sql
history_entries
  id INTEGER PRIMARY KEY
  dedupe_key TEXT NOT NULL UNIQUE
  browser_name TEXT NOT NULL
  profile_name TEXT NOT NULL
  url TEXT NOT NULL
  title TEXT
  domain TEXT
  visited_at_utc TEXT NOT NULL
  visit_count INTEGER
  source_visit_id INTEGER
  source_url_id INTEGER
  created_at_utc TEXT NOT NULL

import_cursors
  id INTEGER PRIMARY KEY
  browser_name TEXT NOT NULL
  profile_name TEXT NOT NULL
  last_visit_time INTEGER
  last_source_visit_id INTEGER
  updated_at_utc TEXT NOT NULL
  UNIQUE(browser_name, profile_name)

schema_metadata
  key TEXT PRIMARY KEY
  value TEXT NOT NULL
```

### Initial Indexes

```sql
CREATE UNIQUE INDEX idx_history_entries_dedupe_key
ON history_entries(dedupe_key);

CREATE INDEX idx_history_entries_visited_at
ON history_entries(visited_at_utc);

CREATE INDEX idx_history_entries_domain
ON history_entries(domain);

CREATE INDEX idx_history_entries_url
ON history_entries(url);

CREATE INDEX idx_history_entries_title
ON history_entries(title);
```

Indexes may be adjusted after Phase 9 performance profiling.

## Proposed Folder Structure

The project should use a `src` layout.

```text
browser-history-tracker/
  README.md
  pyproject.toml
  requirements-dev.txt
  .gitignore
  Utility.py
  docs/
    requirements.md
    architecture.md
    troubleshooting.md
  src/
    browser_history_tracker/
      __init__.py
      __main__.py
      cli.py
      config.py
      logging_config.py
      models.py
      browser/
        __init__.py
        discovery.py
        chromium_reader.py
        snapshot.py
        timestamps.py
      ingestion/
        __init__.py
        service.py
        batching.py
      monitoring/
        __init__.py
        polling.py
      storage/
        __init__.py
        sqlite_repository.py
        text_writer.py
        json_exporter.py
        migrations.py
      dedupe/
        __init__.py
        hashing.py
        cache.py
      analytics/
        __init__.py
        service.py
      errors.py
  tests/
    conftest.py
    fixtures/
      mock_chrome_history.sql
      mock_edge_history.sql
    unit/
      test_timestamps.py
      test_dedupe.py
      test_discovery.py
      test_reader.py
      test_storage.py
    integration/
      test_import_pipeline.py
      test_monitor_polling.py
```

### `Utility.py` Role

`Utility.py` currently exists in the workspace. During Phase 3, it should either:

- Become a thin compatibility entrypoint that calls `browser_history_tracker.cli.main`, or
- Be replaced by the package CLI entrypoint after confirming the user's preference.

The recommended approach is to keep it as a thin entrypoint to avoid surprising users who already have it open.

## Step 3: Implementation Plan

### Task 1: Define Architecture Style

- Objective: Choose the organizing pattern for the project.
- Expected input: Phase 1 requirements.
- Expected output: Layered architecture with pipeline flow and adapter boundaries.
- Files created or modified: `docs/architecture.md`.

### Task 2: Define Components

- Objective: Identify each subsystem and its responsibility.
- Expected input: Functional and non-functional requirements.
- Expected output: Component diagram and component descriptions.
- Files created or modified: `docs/architecture.md`.

### Task 3: Define Data Flow

- Objective: Show how history data moves through the system.
- Expected input: Browser source model and storage requirements.
- Expected output: Data flow diagram and workflow description.
- Files created or modified: `docs/architecture.md`.

### Task 4: Define Class Model

- Objective: Identify core classes and their relationships.
- Expected input: Component boundaries and domain concepts.
- Expected output: Class diagram and responsibility descriptions.
- Files created or modified: `docs/architecture.md`.

### Task 5: Define Folder Structure

- Objective: Prepare a production-friendly package layout.
- Expected input: Architecture and future phase requirements.
- Expected output: Proposed `src` layout and test layout.
- Files created or modified: `docs/architecture.md`.

### Task 6: Update README

- Objective: Reflect Phase 2 completion and next phase.
- Expected input: Architecture document.
- Expected output: README phase status update.
- Files created or modified: `README.md`.

## Step 4: Code

No runtime application code is implemented in Phase 2.

This phase produces architecture documentation only. Runtime files, packaging metadata, configuration files, and tests belong to Phase 3 and later.

Files added or modified in this phase:

- `docs/architecture.md`
- `README.md`

## Step 5: Code Explanation

There is no runtime code to explain in Phase 2.

The architecture choices are:

- A `src` package layout to avoid import ambiguity.
- A domain model centered on `BrowserProfile`, `HistoryRecord`, and `ImportCursor`.
- A streaming ingestion pipeline to keep memory usage bounded.
- Separate adapters for browser databases, application database storage, text writing, and JSON export.
- SQLite unique constraints as the durable source of truth for duplicate prevention.
- A polling monitor first, with a clean boundary that allows file watching later.
- A local-first storage design that keeps privacy risks contained.

## Step 6: Testing

No automated tests are added in Phase 2 because no runtime behavior has been implemented.

The architecture defines the future test plan:

- Unit tests for timestamp conversion.
- Unit tests for dedupe key generation.
- Unit tests for browser profile discovery using temporary directories.
- Unit tests for SQLite reader behavior using mock Chromium databases.
- Unit tests for storage insert and duplicate behavior.
- Integration tests for the full import pipeline.
- Integration tests for polling monitor cursor advancement.
- Performance tests for large mock datasets.

Expected test edge cases:

- Empty browser history database.
- Missing browser profile.
- Missing `History` file.
- Locked or unreadable source database.
- Null or empty page title.
- Repeated URL visits at different times.
- Same URL and timestamp across different profiles.
- Very long URLs.
- Non-ASCII titles and URLs.
- Corrupt or incompatible SQLite database.

## Step 7: Optimization

Architecture-level optimization decisions:

- Use SQLite source reads with `fetchmany`.
- Keep batch size configurable.
- Use temporary file snapshots instead of memory snapshots.
- Store dedupe keys in a unique index.
- Save cursors per browser and profile.
- Use UTC timestamps for stable comparisons.
- Delay domain parsing to ingestion so analytics can query indexed domains.
- Keep analytics read-only and database-backed.

Potential future improvements:

- Add WAL tuning for application SQLite writes after benchmarking.
- Add optional file system notifications if polling is too expensive.
- Add FTS5 indexes for full-text search if SQLite build support is available.
- Add compressed JSONL export for very large exports.

No implementation changes are made in this phase because these optimizations affect later runtime modules.

## Step 8: Git

Suggested branch name:

```bash
feature/system-architecture
```

If currently on `feature/requirements-analysis`, suggested commands are:

```bash
git checkout -b feature/system-architecture
git add README.md docs/architecture.md
git commit -m "Document system architecture for browser history tracker"
```

If Git reports dubious ownership in this sandbox, use a one-command override for inspection:

```bash
git -c safe.directory=E:/Z-TASKS status --short
```

Suggested merge strategy:

- Review architecture against Phase 1 requirements.
- Merge into `main` before Phase 3 project setup.
- Squash merge is acceptable because this phase is documentation-only.

## Step 9: Documentation

README updates made in this phase:

- Current phase changed to Phase 2.
- Architecture document added to the documentation list.
- Development phase checklist updated.
- Next phase changed to Project Setup.

## Step 10: Validation

### Requirement Satisfaction

Phase 2 satisfies the requested architecture outputs:

- High-level architecture is documented.
- Low-level architecture is documented.
- Component diagram is documented.
- Data flow diagram is documented.
- Class diagram is documented.
- Folder structure is documented.

### Production Readiness

The architecture is ready to guide implementation.

The application is not production-ready yet because runtime code, packaging, tests, and storage schemas have not been implemented.

### Memory Usage

The architecture preserves the Phase 1 memory constraint:

- Streaming readers.
- Bounded batches.
- Durable dedupe indexes.
- Cursor-based incremental monitoring.
- Buffered output writers.

### Remaining Issues

- Phase 3 must create the actual Python project structure.
- Phase 3 must choose Python version and dependency management.
- Phase 3 must configure logging and baseline development tools.
- Phase 4 must confirm Chromium history schemas through mock and real-compatible SQLite structures.
- Later phases must validate performance with large datasets.

