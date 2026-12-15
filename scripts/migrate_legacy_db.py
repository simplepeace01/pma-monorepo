"""Safely copy an existing legacy PMA SQLite database without modifying it."""
import argparse
import os
import shutil
import sqlite3
from pathlib import Path

REQUIRED_TABLES = {"ideas", "content_assets"}

def validate_database(path: Path) -> None:
    with sqlite3.connect(f"file:{path.resolve()}?mode=ro", uri=True) as connection:
        result = connection.execute("PRAGMA integrity_check").fetchone()
        if not result or result[0] != "ok":
            raise ValueError(f"SQLite integrity check failed for {path}")
        tables = {row[0] for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )}
        missing = REQUIRED_TABLES - tables
        if missing:
            raise ValueError(f"Database is missing required PMA tables: {', '.join(sorted(missing))}")

def migrate_database(source: Path, destination: Path) -> Path:
    source = source.expanduser().resolve()
    destination = destination.expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(f"Source database does not exist: {source}")
    if source == destination:
        raise ValueError("Source and destination must be different files")
    if destination.exists():
        raise FileExistsError(f"Destination already exists; refusing to overwrite: {destination}")
    validate_database(source)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".migration-tmp")
    if temporary.exists():
        raise FileExistsError(f"Temporary migration file already exists: {temporary}")
    try:
        shutil.copy2(source, temporary)
        validate_database(temporary)
        # Exclusive creation prevents silently replacing a file created concurrently.
        fd = os.open(destination, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        os.close(fd)
        os.replace(temporary, destination)
    except Exception:
        if temporary.exists():
            temporary.unlink()
        if destination.exists() and destination.stat().st_size == 0:
            destination.unlink()
        raise
    return destination

def main():
    parser = argparse.ArgumentParser(description="Copy a legacy PMA SQLite database safely.")
    parser.add_argument("source", type=Path, help="Path to the original pma.sqlite3")
    parser.add_argument("destination", type=Path, help="New repository data/pma.sqlite3 path")
    args = parser.parse_args()
    result = migrate_database(args.source, args.destination)
    print(f"Database copied and validated: {result}")
    print("The source database was left unchanged.")

if __name__ == "__main__":
    main()
