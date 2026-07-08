"""Command-line interface for the browser history tracker."""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from browser_history_tracker import __version__
from browser_history_tracker.config import AppConfig, load_config
from browser_history_tracker.ingestion.importer import run_import
from browser_history_tracker.logging_config import configure_logging


def build_parser() -> argparse.ArgumentParser:
    """Build the top-level argument parser."""
    shared_options = argparse.ArgumentParser(add_help=False)
    shared_options.add_argument(
        "--config",
        help="Path to a JSON configuration file.",
    )

    parser = argparse.ArgumentParser(
        prog="browser-history-tracker",
        description="Local-first browser history tracking utility.",
        parents=[shared_options],
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    subparsers = parser.add_subparsers(dest="command")

    status_parser = subparsers.add_parser(
        "status",
        parents=[shared_options],
        help="Show the resolved project configuration.",
    )
    status_parser.set_defaults(handler=handle_status)

    import_parser = subparsers.add_parser(
        "import",
        parents=[shared_options],
        help="Import browser history into the configured local outputs.",
    )
    import_parser.set_defaults(handler=handle_import)

    return parser


def handle_status(config: AppConfig) -> int:
    """Print a short configuration summary."""
    print(f"App data: {config.app_data_dir}")
    print(f"Database: {config.database_path}")
    print(f"Text output: {config.text_output_path}")
    print(f"Log directory: {config.log_dir}")
    print(f"Batch size: {config.batch_size}")
    print(f"Polling interval: {config.polling_interval_seconds}s")
    print(f"Browsers: {', '.join(config.enabled_browsers)}")
    return 0


def handle_import(config: AppConfig) -> int:
    """Import browser history into the configured text and SQLite outputs."""
    summary = run_import(config)
    print(f"Profiles seen: {summary.profiles_seen}")
    print(f"Records seen: {summary.records_seen}")
    print(f"Records inserted: {summary.records_inserted}")
    print(f"Duplicates skipped: {summary.duplicates_skipped}")
    print(f"Errors: {summary.errors}")
    print(f"Text output: {config.text_output_path}")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command-line interface."""
    parser = build_parser()
    args = parser.parse_args(argv)

    handler = getattr(args, "handler", None)
    if handler is None:
        parser.print_help()
        return 0

    config = load_config(args.config)
    configure_logging(config)

    return int(handler(config))
