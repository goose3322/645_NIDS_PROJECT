
from flask import Flask, jsonify, request

from database.database import (
    db_get_recent_alerts,
    db_get_alert_stats,
    db_get_traffic_stats,
    db_get_dashboard_stats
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


@app.route("/health", methods=["GET"])
def route_health():
    """Check whether the NIDS dashboard backend is running."""
    return jsonify({
        "status": "online",
        "application": "NIDS Dashboard",
        "message": "Backend is running successfully."
    })


@app.route("/metrics", methods=["GET"])
def route_metrics():
    """Fetch dashboard metrics."""
    return jsonify(db_get_dashboard_stats())


@app.route("/alerts", methods=["GET"])
def route_alerts():
    """Fetch recent alerts from the database."""
    severity = request.args.get("severity")
    limit = request.args.get("limit", default=50, type=int)

    limit = max(1, min(limit, 100))

    alerts = db_get_recent_alerts(
        limit=limit,
        severity=severity
    )

    return jsonify({"alerts": alerts})


@app.route("/traffic-stats", methods=["GET"])
def route_traffic_stats():
    """Fetch alert activity over time."""
    return jsonify(db_get_traffic_stats())


@app.route("/alert-stats", methods=["GET"])
def route_alert_stats():
    """Fetch alert severity distribution."""
    return jsonify(db_get_alert_stats())


@app.route("/dashboard-stats", methods=["GET"])
def route_dashboard_stats():
    """Fetch overall dashboard statistics."""
    return jsonify(db_get_dashboard_stats())


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
