# Phase 1: Requirements Analysis

## Step 1: Goal

Phase 1 defines what the browser history tracking utility must do, how well it must do it, and what assumptions shape the rest of the project.

This phase is needed because the application will touch local browser profile data, long-running monitoring, duplicate detection, SQLite storage, text export, and later analytics. Clear requirements reduce implementation drift and make later design choices testable.

This phase fits into the overall system as the foundation for Phase 2, where these requirements will be converted into architecture, components, data flow, classes, and folder structure.

## Step 2: System Design

### Inputs

- Chromium browser history databases from Google Chrome and Microsoft Edge.
- Browser profile directories, including default and named profiles.
- Existing historical records already present before the utility starts.
- New browsing records written while the utility is running.
- Configuration values such as browser paths, output paths, polling interval, log level, and storage settings.

### Outputs

- Functional and non-functional requirements.
- Constraints and assumptions.
- Initial data model expectations for history records.
- Initial validation criteria for later phases.
- README update describing Phase 1 status.

### Internal Workflow

```text
User goal
  |
  v
Requirement discovery
  |
  v
Functional requirements
  |
  v
Non-functional requirements
  |
  v
Constraints and assumptions
  |
  v
Validation checklist for later phases
```

### Dependencies

No runtime dependencies are required for this phase.

Likely future dependencies identified during requirements analysis:

- Python standard library modules: `sqlite3`, `pathlib`, `datetime`, `logging`, `hashlib`, `json`, `shutil`, `tempfile`.
- `pytest` for tests.
- Optional later dependencies for file watching, profiling, analytics, or dashboards.

### Algorithms

No production algorithm is implemented in Phase 1. The requirements imply these future algorithmic needs:

- Streaming reads from browser SQLite databases using cursors and bounded batch sizes.
- Timestamp conversion from Chromium WebKit timestamps to Python timezone-aware datetimes.
- Duplicate detection using a stable key or hash derived from browser, profile, URL, title, visit time, and visit metadata.
- Incremental polling using the most recent processed visit timestamp or row identifier.
- Database indexing for efficient search, deduplication, and analytics.

### Complexity

Phase 1 documentation complexity:

- Time complexity: O(R), where R is the number of requirements captured.
- Space complexity: O(R), for the generated documentation.

Expected future runtime complexity targets:

- Historical import should process N records in O(N) time.
- Historical import memory usage should remain O(B), where B is a configurable batch size.
- Duplicate checks should target O(1) average-case lookup using indexed storage or a bounded cache.
- Search and analytics should rely on database indexes to avoid full scans where practical.

### Memory Optimization Strategy

Phase 1 records memory requirements that later phases must satisfy:

- Never load millions of browser history rows into memory at once.
- Use generator-style readers and batch inserts.
- Keep caches bounded and reconstructable from durable storage.
- Prefer SQLite indexes over large in-process lookup structures.
- Write human-readable logs and exports through buffered file I/O.

## Step 3: Implementation Plan

### Task 1: Capture Functional Requirements

- Objective: Define user-visible capabilities.
- Expected input: Master project prompt.
- Expected output: Functional requirements list.
- Files created or modified: `docs/requirements.md`.

### Task 2: Capture Non-Functional Requirements

- Objective: Define quality attributes such as scalability, reliability, security, maintainability, and portability.
- Expected input: Master project prompt and expected production behavior.
- Expected output: Non-functional requirements list.
- Files created or modified: `docs/requirements.md`.

### Task 3: Capture Constraints

- Objective: Identify technical and operational limits that affect design.
- Expected input: Browser behavior, OS file access realities, project prompt.
- Expected output: Constraints list.
- Files created or modified: `docs/requirements.md`.

### Task 4: Capture Assumptions

- Objective: Make unresolved decisions explicit before architecture begins.
- Expected input: Current workspace state and master prompt.
- Expected output: Assumptions list.
- Files created or modified: `docs/requirements.md`.

### Task 5: Update Project README

- Objective: Make the project state clear to future contributors.
- Expected input: Phase 1 findings.
- Expected output: Starter README with status, scope, and next phase.
- Files created or modified: `README.md`.

## Step 4: Code

No application code is implemented in Phase 1.

This is intentional. The master prompt requires iterative development, and Phase 1 output is requirements analysis. Creating runtime modules now would skip architecture and setup decisions that belong to later phases.

Files added in this phase:

- `docs/requirements.md`
- `README.md`

## Functional Requirements

### FR-001: Historical Browser History Import

The utility must read existing browsing history from Chromium-based browser SQLite history databases.

Supported browsers for the initial product:

- Google Chrome.
- Microsoft Edge.

### FR-002: Multiple Profile Support

The utility must detect and read multiple browser profiles when available.

Examples:

- `Default`
- `Profile 1`
- `Profile 2`
- Other Chromium profile directories that contain a History database.

### FR-003: Locked Database Handling

The utility must avoid directly reading browser databases in a way that fails when the browser is open.

Expected behavior:

- Copy browser history databases to a temporary location before reading.
- Clean up temporary copies after processing.
- Log failures without crashing the entire run.

### FR-004: Efficient Streaming Reads

The utility must process large history databases using streaming or bounded batch reads.

It must not load all records into memory.

### FR-005: Chromium Timestamp Parsing

The utility must convert Chromium timestamps into Python datetimes.

The implementation should preserve enough precision for duplicate detection and ordering.

### FR-006: Real-Time Activity Capture

The utility must continuously capture new browsing records after the initial import.

The first version may use polling. A later version may add file system event monitoring if it improves efficiency and reliability.

### FR-007: Incremental Monitoring

The real-time monitor must avoid repeatedly processing the full browser history database.

It should track a durable cursor such as the latest processed visit time, visit row ID, or internal record identity.

### FR-008: Duplicate Prevention

The utility must prevent duplicate history entries across:

- Repeated imports.
- Application restarts.
- Browser profiles.
- Storage outputs.

### FR-009: Searchable Database Storage

The utility must store records in a searchable SQLite database controlled by the application.

The database must support:

- Inserts.
- Duplicate prevention.
- URL search.
- Title search.
- Date filtering.
- Domain-based analytics in a later phase.

### FR-010: Human-Readable Text Storage

The utility must also write browser history to a human-readable text file.

The text file should be append-friendly, stable, and easy to inspect.

### FR-011: JSON Export

The utility must support exporting history records to JSON in a later storage phase.

The JSON export must be streamable for large datasets.

### FR-012: Analytics

The utility must eventually provide analytics for:

- Most visited sites.
- Daily activity.
- Hourly activity.
- Domain statistics.
- Search results.

### FR-013: Configuration

The utility must support configurable values for:

- Browsers to scan.
- Browser profile roots.
- Application database path.
- Text output path.
- JSON export path.
- Polling interval.
- Batch size.
- Log level.

### FR-014: Logging

The utility must log operational events, warnings, and failures.

Logs should be useful for troubleshooting but must avoid exposing more sensitive browsing data than necessary.

### FR-015: Command-Line Operation

The utility should expose a command-line interface in a later phase.

Expected commands may include:

- Import historical history.
- Start real-time monitoring.
- Export JSON.
- Run analytics.
- Search records.

## Non-Functional Requirements

### NFR-001: Scalability

The utility must handle millions of records without excessive memory usage.

### NFR-002: Memory Efficiency

Memory usage must be bounded primarily by batch size, not total history size.

### NFR-003: Reliability

Browser database read failures, locked files, missing profiles, malformed records, or permission errors must be handled gracefully.

### NFR-004: Data Integrity

The application database must enforce duplicate prevention with stable constraints or indexes.

### NFR-005: Maintainability

The codebase must use a modular structure with clear boundaries between:

- Browser discovery.
- History reading.
- Monitoring.
- Storage.
- Duplicate detection.
- Analytics.
- Configuration.
- CLI.

### NFR-006: Testability

The project must include unit and integration tests using pytest.

Browser database behavior should be tested using mock SQLite databases rather than a user's real browser data.

### NFR-007: Observability

The utility must provide structured and useful logging for imports, monitoring loops, storage writes, and errors.

### NFR-008: Security and Privacy

The utility handles sensitive browsing data and must:

- Store data only in user-configured local paths by default.
- Avoid network transmission unless explicitly added in a future feature.
- Avoid logging full sensitive URLs by default where possible.
- Document privacy implications clearly.

### NFR-009: Portability

The project should start with Windows support because the current workspace is on Windows.

The architecture should leave room for macOS and Linux path discovery later.

### NFR-010: Extensibility

The design must allow future features such as dashboards, APIs, visualizations, machine learning, synchronization, encryption, and authentication without rewriting the core ingestion pipeline.

### NFR-011: Performance

Historical import must use batch reads and batch writes.

The storage layer must create indexes for common lookups and deduplication.

### NFR-012: Documentation Quality

Each phase must keep README and project documentation current.

## Constraints

### C-001: Browser History Format

Chrome and Edge use SQLite databases for history, but schema details may vary by browser version.

The implementation must inspect and query only the columns needed for the current phase.

### C-002: Browser Locks

Browsers may lock or actively write to history databases while running.

The application should read from temporary copies instead of directly from live databases.

### C-003: Sensitive Local Data

Browsing history is private data.

The utility must avoid unnecessary data exposure in logs, errors, tests, documentation examples, and future exports.

### C-004: Large Datasets

The application must assume history tables can contain millions of rows.

This rules out all-at-once reads and all-at-once duplicate caches.

### C-005: Local-First Product

The initial product must be local-first.

Cloud synchronization, web dashboards, remote APIs, and authentication are future extensions.

### C-006: Current Workspace State

The current workspace contains an empty `Utility.py` file and no Git repository.

Project setup and Git initialization belong to Phase 3.

### C-007: Python Version

The exact Python version is not yet specified.

Phase 3 should choose and document a supported version. Python 3.11 or newer is a reasonable starting assumption.

## Assumptions

### A-001: Initial Operating System

Initial development targets Windows.

The expected default browser paths are likely under `%LOCALAPPDATA%`, but exact path handling will be defined in Phase 2 and implemented in later phases.

### A-002: Initial Storage Database

The application will use SQLite for its own searchable storage database.

### A-003: Polling Is Acceptable Initially

Real-time monitoring can begin with a configurable polling loop.

File system notifications may be evaluated later.

### A-004: No Browser Extension Initially

The initial utility reads local browser history databases rather than using a browser extension.

### A-005: No Cloud Features Initially

The first production version stores data locally only.

### A-006: Deduplication Key

A stable deduplication key will likely include browser, profile, URL, title, visit time, and Chromium visit metadata.

The final key will be chosen after examining the browser history schema in Phase 4.

### A-007: CLI First

The initial user interface will likely be command-line based.

Dashboards and web interfaces are future enhancements.

## Step 5: Code Explanation

There is no runtime code to explain in Phase 1.

The documentation structure is the deliverable:

- The goal section explains why this phase exists.
- The system design section defines inputs, outputs, workflow, dependencies, algorithms, complexity, and memory strategy.
- The requirements sections define what later phases must build and validate.
- The constraints and assumptions sections identify decisions that must be respected or revisited later.

## Step 6: Testing

No automated tests are added in Phase 1 because no runtime behavior has been implemented.

Validation for this phase is documentation review:

- Functional requirements are present.
- Non-functional requirements are present.
- Constraints are present.
- Assumptions are present.
- Memory and performance expectations are documented.
- Phase boundaries are respected.

Future tests identified by this phase:

- Mock Chrome and Edge SQLite history databases.
- Multiple profile discovery tests.
- Locked database copy tests.
- Timestamp conversion tests.
- Streaming reader tests that verify bounded memory behavior.
- Duplicate detection tests.
- Storage integration tests.
- Real-time polling tests using temporary databases.

## Step 7: Optimization

No code optimization is applicable in Phase 1.

Requirements-level optimization decisions:

- Use streaming and batching for all high-volume data paths.
- Prefer application SQLite indexes over large in-memory indexes.
- Keep duplicate caches bounded.
- Avoid expensive full-database scans during real-time monitoring.
- Separate ingestion, storage, and analytics so each can be optimized independently.

## Step 8: Git

The current workspace is not a Git repository.

Suggested branch name:

```bash
feature/requirements-analysis
```

Suggested commands after Git is initialized in Phase 3:

```bash
git checkout -b feature/requirements-analysis
git add README.md docs/requirements.md
git commit -m "Document browser history tracker requirements"
```

Suggested merge strategy:

- Open a pull request from `feature/requirements-analysis` into `main`.
- Review requirements before starting Phase 2 architecture.
- Squash merge is acceptable because this phase is documentation-only.

## Step 9: Documentation

README updates made in this phase:

- Project purpose.
- Current phase status.
- High-level requirements summary.
- Privacy note.
- Next phase guidance.

## Step 10: Validation

### Requirement Satisfaction

Phase 1 satisfies the requested output:

- Functional requirements are documented.
- Non-functional requirements are documented.
- Constraints are documented.
- Assumptions are documented.

### Production Readiness

The project is not production-ready yet because this is Phase 1 only.

The requirements are ready to feed Phase 2 architecture.

### Memory Usage

No runtime memory is used because no application code exists yet.

The requirements explicitly constrain future implementations to bounded memory usage.

### Remaining Issues

- Git repository initialization is pending Phase 3.
- Python version selection is pending Phase 3.
- Architecture is pending Phase 2.
- Runtime implementation is pending later phases.
- Browser schema details must be confirmed during Phase 4.

