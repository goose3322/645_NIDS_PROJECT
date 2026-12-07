
from flask import Flask, jsonify, request
from database.database import (
    get_recent_alerts,
    get_alert_stats,
    get_traffic_stats,
    get_dashboard_stats
)

app = Flask(__name__)
ALLOWED_ORIGINS = {
    "http://localhost:5173",
    "http://127.0.0.1:5173",
}


@app.after_request
def add_cors_headers(response):
    origin = request.headers.get("Origin")
    if origin in ALLOWED_ORIGINS:
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Vary"] = "Origin"
    return response


@app.route("/api/health", methods=["GET"])
def health_check():
    """Check whether the NIDS dashboard backend is running."""
    return jsonify({
        "status": "online",
        "application": "NIDS Dashboard API",
        "message": "Backend is running successfully."
    })
    
@app.route("/metrics", methods=["GET"])
def get_metrics():
    """Fetch metrics for the NIDS dashboard."""
    return jsonify({
        "packets": "9241",
        "total_alerts": "12",
        "high_severity": "3",
        "interfaces": "2"
    })
    
@app.route("/alerts", methods=["GET"])
def get_alerts():
    severity = request.args.get("severity")
    limit = request.args.get("limit", default=50, type=int)

    limit = max(1, min(limit, 100))

    alerts = get_recent_alerts(
        limit=limit,
        severity=severity
    )

    return jsonify({"alerts": alerts})
    
@app.route("/traffic-stats", methods=["GET"])
def traffic_stats():
    return jsonify(get_traffic_stats())


@app.route("/alert-stats", methods=["GET"])
def alert_stats():
    return jsonify(get_alert_stats())

@app.route("/dashboard-stats", methods=["GET"])
def dashboard_stats():
    return jsonify(get_dashboard_stats())

"""@app.route("/recent-alerts", methods=["GET"])
def get_alerts():
    severity = request.args.get("severity")
    limit = request.args.get("limit", default=50, type=int)

    # Keep requests within reasonable bounds
    limit = max(1, min(limit, 100))

    alerts = get_recent_alerts(
        limit=limit,
        severity=severity
    )

    return jsonify({
        "alerts": alerts
    })
"""
DUMMY_ALERTS = [
    {
        "id": 1,
        "timestamp": "2026-12-06T21:15:30+00:00",
        "rule": "syn_flood",
        "severity": "High",
        "source_ip": "172.16.2.90",
        "destination_ip": "172.16.1.229",
        "message": "Possible SYN flood detected",
        "event_count": 145
    },
    {
        "id": 2,
        "timestamp": "2026-12-06T21:14:12+00:00",
        "rule": "port_scan",
        "severity": "Medium",
        "source_ip": "172.16.2.90",
        "destination_ip": "172.16.1.229",
        "message": "Multiple destination ports scanned",
        "event_count": 24
    },
    {
        "id": 3,
        "timestamp": "2026-12-06T21:10:45+00:00",
        "rule": "icmp_sweep",
        "severity": "Medium",
        "source_ip": "172.16.2.90",
        "destination_ip": "172.16.1.229",
        "message": "ICMP sweep activity detected",
        "event_count": 5
    },
    {
        "id": 4,
        "timestamp": "2026-12-06T21:08:20+00:00",
        "rule": "port_scan",
        "severity": "Medium",
        "source_ip": "172.16.2.90",
        "destination_ip": "172.16.1.229",
        "message": "Possible TCP port scan detected",
        "event_count": 32
    },
    {
        "id": 5,
        "timestamp": "2026-12-06T21:02:05+00:00",
        "rule": "syn_flood",
        "severity": "High",
        "source_ip": "172.16.2.90",
        "destination_ip": "172.16.1.229",
        "message": "Elevated SYN packet rate detected",
        "event_count": 210
    },
    {
        "id": 6,
        "timestamp": "2026-12-06T20:58:40+00:00",
        "rule": "icmp_sweep",
        "severity": "Low",
        "source_ip": "172.16.2.90",
        "destination_ip": "172.16.1.229",
        "message": "ICMP echo requests detected",
        "event_count": 2
    }
]


@app.route("/recent-alerts", methods=["GET"])
def get_recent_alerts():
    severity = request.args.get("severity")
    limit = request.args.get("limit", default=50, type=int)

    # Filter the dummy data by severity, if requested
    alerts = DUMMY_ALERTS

    if severity:
        alerts = [
            alert for alert in alerts
            if alert["severity"].lower() == severity.lower()
        ]

    # Apply the requested limit
    alerts = alerts[:max(1, min(limit, 100))]

    return jsonify({
        "alerts": alerts
    })

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
