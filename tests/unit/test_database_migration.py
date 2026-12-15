import sqlite3

import pytest

from scripts.migrate_legacy_db import migrate_database


def make_database(path):
    with sqlite3.connect(path) as connection:
        connection.execute("CREATE TABLE ideas (id TEXT PRIMARY KEY, raw_input TEXT NOT NULL, source TEXT NOT NULL, user_id TEXT, created_at TEXT NOT NULL)")
        connection.execute("CREATE TABLE content_assets (id TEXT PRIMARY KEY, idea_id TEXT NOT NULL, platform TEXT NOT NULL, content_json TEXT NOT NULL, provider TEXT, model TEXT, created_at TEXT NOT NULL)")
        connection.execute("INSERT INTO ideas VALUES ('i1','sample idea','test','u1','2026-01-01T00:00:00Z')")


def test_migrate_database_copies_and_preserves_source(tmp_path):
    source = tmp_path / "legacy.sqlite3"
    destination = tmp_path / "new" / "pma.sqlite3"
    make_database(source)
    migrate_database(source, destination)
    with sqlite3.connect(source) as original, sqlite3.connect(destination) as migrated:
        assert original.execute("SELECT COUNT(*) FROM ideas").fetchone()[0] == 1
        assert migrated.execute("SELECT raw_input FROM ideas").fetchone()[0] == "sample idea"


def test_migration_refuses_to_overwrite_destination(tmp_path):
    source = tmp_path / "legacy.sqlite3"
    destination = tmp_path / "existing.sqlite3"
    make_database(source)
    destination.write_text("keep me")
    with pytest.raises(FileExistsError):
        migrate_database(source, destination)
    assert destination.read_text() == "keep me"


def test_migration_rejects_database_without_pma_tables(tmp_path):
    source = tmp_path / "wrong.sqlite3"
    with sqlite3.connect(source) as connection:
        connection.execute("CREATE TABLE unrelated (id INTEGER)")
    with pytest.raises(ValueError, match="missing required PMA tables"):
        migrate_database(source, tmp_path / "copy.sqlite3")
