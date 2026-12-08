
from flask import Flask, jsonify, request
from flask_cors import CORS
from apscheduler.schedulers.background import BackgroundScheduler

from services import get_all_services, update_service
from detector import detect_failures
from database import (
    init_db,
    save_incidents,
    get_all_incidents,
    resolve_incidents
)

app = Flask(__name__)
CORS(app)

# Initialize database
init_db()


# Automatic monitoring and incident recovery
def automatic_monitoring():

    service_list = get_all_services()

    for service in service_list:

        service_name = service["service_name"]

        # Detect problems in the current service
        incidents = detect_failures([service])

        # Identify currently active issues
        active_issues = [
            incident["issue"] for incident in incidents
        ]

        # Save new incidents
        if incidents:
            save_incidents(incidents)

        # Resolve incidents that are no longer active
        resolve_incidents(service_name, active_issues)

    print("SentryFlow: Monitoring and recovery check completed")


# Home route
@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to SentryFlow Backend",
        "status": "Running"
    })


# Check backend health
@app.route("/api/health")
def health():
    return jsonify({
        "status": "healthy",
        "project": "SentryFlow"
    })


# Get all monitored services
@app.route("/api/services")
def services():

    service_list = get_all_services()

    return jsonify(service_list)


# Run failure detection manually
@app.route("/api/monitor", methods=["GET"])
def monitor():

    service_list = get_all_services()
    total_incidents = []

    for service in service_list:

        service_name = service["service_name"]

        incidents = detect_failures([service])

        active_issues = [
            incident["issue"] for incident in incidents
        ]

        if incidents:
            save_incidents(incidents)

        resolve_incidents(service_name, active_issues)

        total_incidents.extend(incidents)

    return jsonify({
        "message": "Monitoring completed",
        "services_checked": len(service_list),
        "incidents_detected": len(total_incidents),
        "incidents": total_incidents
    })


# Get all stored incidents
@app.route("/api/incidents")
def incidents():

    records = get_all_incidents()
    result = []

    for record in records:

        result.append({
            "id": record[0],
            "service_name": record[1],
            "issue": record[2],
            "message": record[3],
            "severity": record[4],
            "timestamp": record[5],
            "status": record[6]
        })

    return jsonify(result)


# Simulate a service condition for testing
@app.route("/api/services/<path:service_name>/simulate", methods=["POST"])
def simulate_service(service_name):

    data = request.get_json(silent=True) or {}

    status = data.get("status")
    response_time = data.get("response_time_ms")

    if status not in ["HEALTHY", "FAILED"]:
        return jsonify({
            "error": "Invalid service status"
        }), 400

    if (
        not isinstance(response_time, int)
        or isinstance(response_time, bool)
        or response_time < 0
    ):
        return jsonify({
            "error": "Invalid response time"
        }), 400

    updated = update_service(
        service_name,
        status,
        response_time
    )

    if not updated:
        return jsonify({
            "error": "Service not found"
        }), 404

    return jsonify({
        "message": "Service updated successfully",
        "service": service_name,
        "status": status,
        "response_time_ms": response_time
    })


# Start application and automatic monitoring
if __name__ == "__main__":

    print("Starting SentryFlow Backend...")

    scheduler = BackgroundScheduler()

    scheduler.add_job(
        automatic_monitoring,
        trigger="interval",
        seconds=10,
        id="sentryflow_monitoring"
    )

    scheduler.start()

    print("Automatic monitoring started: Every 10 seconds")

    try:
        app.run(
            host="127.0.0.1",
            port=5000,
            debug=False
        )

    finally:
        scheduler.shutdown()
