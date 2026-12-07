
import sqlite3
import json
from pathlib import Path
from datetime import datetime, timedelta, timezone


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
        
def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection
        
# ========================
# INSERTS
# ========================
def insert_packet_event(event):
    """Insert one normalized packet event into the database."""

    connection = get_connection()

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

    connection = get_connection()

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

# ========================
# GETS
# ========================

def db_get_alert_stats():
    connection = get_connection()

    try:
        rows = connection.execute("""
            SELECT severity, COUNT(*) AS total
            FROM alerts
            GROUP BY severity
        """).fetchall()

        severity_order = ["High", "Medium", "Low"]

        counts = {
            row["severity"]: row["total"]
            for row in rows
        }

        labels = severity_order
        data = [counts.get(severity, 0) for severity in severity_order]

        return {
            "labels": labels,
            "data": data,
            "total": sum(data)
        }

    finally:
        connection.close()


def db_get_traffic_stats():
    connection = get_connection()

    try:
        now = datetime.now(timezone.utc)

        # Round down to the nearest five-minute interval
        current_bucket = now.replace(
            minute=(now.minute // 5) * 5,
            second=0,
            microsecond=0
        )

        start_time = current_bucket - timedelta(minutes=45)

        # Generate ten five-minute buckets
        buckets = [
            start_time + timedelta(minutes=5 * i)
            for i in range(10)
        ]

        # Initialize every bucket to zero
        counts = {
            bucket: {"total": 0, "high": 0}
            for bucket in buckets
        }

        rows = connection.execute("""
            SELECT timestamp, severity
            FROM alerts
            WHERE timestamp >= ?
        """, (start_time.isoformat(),)).fetchall()

        for row in rows:
            timestamp = datetime.fromisoformat(
                row["timestamp"].replace("Z", "+00:00")
            )

            if timestamp.tzinfo is None:
                timestamp = timestamp.replace(tzinfo=timezone.utc)

            timestamp = timestamp.astimezone(timezone.utc)

            bucket = timestamp.replace(
                minute=(timestamp.minute // 5) * 5,
                second=0,
                microsecond=0
            )

            if bucket in counts:
                counts[bucket]["total"] += 1

                if row["severity"] == "High":
                    counts[bucket]["high"] += 1

        return {
            "labels": [bucket.strftime("%H:%M") for bucket in buckets],
            "datasets": [
                {
                    "label": "All alerts",
                    "data": [counts[b]["total"] for b in buckets]
                },
                {
                    "label": "High severity",
                    "data": [counts[b]["high"] for b in buckets]
                }
            ]
        }

    finally:
        connection.close()
    
def db_get_dashboard_stats():
    connection = get_connection()

    try:
        total_packets = connection.execute("""
            SELECT COUNT(*) FROM packet_events
        """).fetchone()[0]

        total_alerts = connection.execute("""
            SELECT COUNT(*) FROM alerts
        """).fetchone()[0]

        high_alerts = connection.execute("""
            SELECT COUNT(*)
            FROM alerts
            WHERE severity = 'High'
        """).fetchone()[0]

        interfaces = connection.execute("""
            SELECT COUNT(DISTINCT interface)
            FROM packet_events
            WHERE interface IS NOT NULL
        """).fetchone()[0]

        return {
            "total_packets": total_packets,
            "total_alerts": total_alerts,
            "high_alerts": high_alerts,
            "interfaces": interfaces
        }

    finally:
        connection.close()    
        
def db_get_recent_alerts(limit=50, severity=None):
    connection = get_connection()

    try:
        query = """
            SELECT
                id,
                timestamp,
                rule,
                severity,
                source_ip,
                destination_ip,
                message,
                event_count,
                details
            FROM alerts
        """

        parameters = []

        if severity:
            query += " WHERE severity = ?"
            parameters.append(severity)

        query += " ORDER BY timestamp DESC, id DESC LIMIT ?"
        parameters.append(limit)

        rows = connection.execute(query, parameters).fetchall()

        alerts = []

        for row in rows:
            alert = dict(row)

            # Convert the stored JSON details into a Python object
            if alert["details"]:
                try:
                    alert["details"] = json.loads(alert["details"])
                except json.JSONDecodeError:
                    pass

            alerts.append(alert)

        return alerts

    finally:
        connection.close()

if __name__ == "__main__":
    initialize_database()
