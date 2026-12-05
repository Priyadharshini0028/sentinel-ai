
import sqlite3
import json
from pathlib import Path
from datetime import datetime, timezone
from contextlib import closing

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DB_PATH = PROJECT_ROOT / "data" / "sentinel_audit.db"


def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.execute("PRAGMA busy_timeout = 10000")

    return connection


def _ensure_schema(connection):
    connection.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            status TEXT NOT NULL,
            total_findings INTEGER NOT NULL,
            findings_json TEXT NOT NULL
        )
    """)


def initialize_database():
    with closing(_connect()) as connection:
        connection.execute("PRAGMA journal_mode=WAL")

        with connection:
            _ensure_schema(connection)


def save_audit(conversation_id, status, findings):
    timestamp = datetime.now(timezone.utc).isoformat()

    with closing(_connect()) as connection:
        with connection:
            _ensure_schema(connection)

            connection.execute("""
                INSERT INTO audit_logs (
                    conversation_id,
                    timestamp,
                    status,
                    total_findings,
                    findings_json
                ) VALUES (?, ?, ?, ?, ?)
            """, (
                conversation_id,
                timestamp,
                status,
                len(findings),
                json.dumps(findings)
            ))


def get_audit_history(limit=50):
    limit = max(1, min(int(limit), 200))

    with closing(_connect()) as connection:
        connection.row_factory = sqlite3.Row

        with connection:
            _ensure_schema(connection)

            rows = connection.execute("""
                SELECT * FROM audit_logs
                ORDER BY id DESC
                LIMIT ?
            """, (limit,)).fetchall()

    results = []

    for row in rows:
        item = dict(row)
        item["findings"] = json.loads(
            item.pop("findings_json")
        )
        results.append(item)

    return results
