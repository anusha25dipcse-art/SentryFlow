
import sqlite3
from datetime import datetime, timezone

DATABASE_NAME = "sentryflow.db"


def get_connection():
    connection = sqlite3.connect(
        DATABASE_NAME,
        timeout=30
    )
    connection.execute("PRAGMA busy_timeout = 30000")
    return connection


def init_db():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("PRAGMA journal_mode=WAL")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            service_name TEXT NOT NULL,
            issue TEXT NOT NULL,
            message TEXT,
            severity TEXT,
            timestamp TEXT NOT NULL,
            status TEXT DEFAULT 'OPEN'
        )
    """)

    cursor.execute("""
        DELETE FROM incidents
        WHERE status = 'OPEN'
        AND id NOT IN (
            SELECT MAX(id)
            FROM incidents
            WHERE status = 'OPEN'
            GROUP BY service_name, issue
        )
    """)

    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS unique_open_incident
        ON incidents (service_name, issue)
        WHERE status = 'OPEN'
    """)

    connection.commit()
    connection.close()


def save_incidents(incidents):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        for incident in incidents:
            cursor.execute("""
                INSERT OR IGNORE INTO incidents
                (service_name, issue, message, severity, timestamp)
                VALUES (?, ?, ?, ?, ?)
            """, (
                incident["service"],
                incident["issue"],
                incident["message"],
                incident["severity"],
                datetime.now(timezone.utc).isoformat()
            ))

        connection.commit()

    finally:
        connection.close()


def get_all_incidents():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT * FROM incidents
            ORDER BY id DESC
        """)

        return cursor.fetchall()

    finally:
        connection.close()


def resolve_incidents(service_name, active_issues):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        if active_issues:
            placeholders = ",".join(
                "?" for _ in active_issues
            )

            cursor.execute(f"""
                UPDATE incidents
                SET status = 'RESOLVED'
                WHERE service_name = ?
                AND status = 'OPEN'
                AND issue NOT IN ({placeholders})
            """, (service_name, *active_issues))

        else:
            cursor.execute("""
                UPDATE incidents
                SET status = 'RESOLVED'
                WHERE service_name = ?
                AND status = 'OPEN'
            """, (service_name,))

        connection.commit()

    finally:
        connection.close()
