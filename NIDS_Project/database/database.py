
import sqlite3
import json
from pathlib import Path

# ========================
# DATABASE SETUP
# ========================

# Locate the database relative to this file
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_ROOT / "data" / "nids.db"


def initialize_database():
    """Create the database and tables if they don't already exist."""

    # Ensure the data directory exists
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Connect to the database (creates it if it doesn't exist)
    connection = sqlite3.connect(DATABASE_PATH)

    try:
        cursor = connection.cursor()

        # Need WAL for concurrent reads/writes
        cursor.execute("PRAGMA journal_mode=WAL")

        # Create packet_events table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS packet_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                interface TEXT,
                packet_size INTEGER,
                src_ip TEXT,
                dst_ip TEXT,
                protocol TEXT,
                src_port INTEGER,
                dst_port INTEGER,
                tcp_flags TEXT,
                icmp_type INTEGER,
                icmp_code INTEGER,
                ttl INTEGER
            )
        """)

        # Create alerts table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                rule TEXT NOT NULL,
                severity TEXT,
                source_ip TEXT,
                destination_ip TEXT,
                message TEXT,
                event_count INTEGER,
                details TEXT
            )
        """)

        # Create indexes to speed up common queries
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_packet_timestamp
            ON packet_events(timestamp)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_packet_src_ip
            ON packet_events(src_ip)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_packet_dst_ip
            ON packet_events(dst_ip)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_alert_timestamp
            ON alerts(timestamp)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_alert_rule
            ON alerts(rule)
        """)

        connection.commit()

        print("Database initialized successfully!")

    finally:
        connection.close()
        
# ========================
# INSERTS
# ========================
def insert_packet_event(event):
    """Insert one normalized packet event into the database."""

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        connection.execute("""
            INSERT INTO packet_events (
                timestamp,
                interface,
                packet_size,
                src_ip,
                dst_ip,
                protocol,
                src_port,
                dst_port,
                tcp_flags,
                icmp_type,
                icmp_code,
                ttl
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            event.get("timestamp"),
            event.get("interface"),
            event.get("packet_size"),
            event.get("src_ip"),
            event.get("dst_ip"),
            event.get("protocol"),
            event.get("src_port"),
            event.get("dst_port"),
            event.get("tcp_flags"),
            event.get("icmp_type"),
            event.get("icmp_code"),
            event.get("ttl")
        ))

        connection.commit()

    finally:
        connection.close()
        

def insert_alert(alert):
    """Insert a detection alert into the database."""

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        connection.execute("""
            INSERT INTO alerts (
                timestamp,
                rule,
                severity,
                source_ip,
                destination_ip,
                message,
                event_count,
                details
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            alert.get("timestamp"),
            alert.get("rule"),
            alert.get("severity"),
            alert.get("source_ip"),
            alert.get("destination_ip"),
            alert.get("message"),
            alert.get("event_count"),
            json.dumps(alert.get("details", {}))
        ))

        connection.commit()

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
