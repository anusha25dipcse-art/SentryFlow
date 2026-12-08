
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

from integration import (
    run_attendance_validation,
    run_attendance_integrity,
    run_containment,
    run_recovery
)

# Member 2: ML Eligibility Prediction
from eligibility_predictor import predict_eligibility

app = Flask(__name__)
CORS(app)

# Initialize database
init_db()


# ==========================================
# AUTOMATIC MONITORING
# ==========================================

def automatic_monitoring():

    service_list = get_all_services()

    for service in service_list:

        service_name = service["service_name"]

        incidents = detect_failures([service])

        active_issues = [
            incident["issue"] for incident in incidents
        ]

        if incidents:
            save_incidents(incidents)

        resolve_incidents(service_name, active_issues)

    print("SentryFlow: Monitoring and recovery check completed")


# ==========================================
# BASIC API ROUTES
# ==========================================

@app.route("/")
def home():

    return jsonify({
        "message": "Welcome to SentryFlow Backend",
        "status": "Running"
    })


@app.route("/api/health")
def health():

    return jsonify({
        "status": "healthy",
        "project": "SentryFlow"
    })


@app.route("/api/services")
def services():

    return jsonify(get_all_services())


# ==========================================
# FAILURE DETECTION
# ==========================================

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


# ==========================================
# INCIDENT MANAGEMENT
# ==========================================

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


# ==========================================
# SERVICE SIMULATION
# ==========================================

@app.route(
    "/api/services/<path:service_name>/simulate",
    methods=["POST"]
)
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


# ==========================================
# ATTENDANCE VALIDATION
# ==========================================

@app.route("/api/attendance/validate", methods=["POST"])
def attendance_validation():

    data = request.get_json(silent=True) or {}
    records = data.get("records")

    if not isinstance(records, list):

        return jsonify({
            "success": False,
            "error": "records must be a list"
        }), 400

    result = run_attendance_validation(records)

    return jsonify({
        "success": True,
        "validation": result
    })


# ==========================================
# ATTENDANCE INTEGRITY
# ==========================================

@app.route("/api/attendance/integrity", methods=["POST"])
def attendance_integrity():

    data = request.get_json(silent=True) or {}

    current_records = data.get("current_records")
    previous_records = data.get("previous_records")

    if not isinstance(current_records, list):

        return jsonify({
            "success": False,
            "error": "current_records must be a list"
        }), 400

    if not isinstance(previous_records, list):

        return jsonify({
            "success": False,
            "error": "previous_records must be a list"
        }), 400

    result = run_attendance_integrity(
        current_records,
        previous_records
    )

    return jsonify({
        "success": True,
        "integrity": result
    })


# ==========================================
# MEMBER 2: ML ELIGIBILITY PREDICTION
# ==========================================

@app.route("/api/eligibility/predict", methods=["POST"])
def eligibility_prediction():

    data = request.get_json(silent=True) or {}

    if "attendance" not in data:

        return jsonify({
            "success": False,
            "error": "attendance is required"
        }), 400

    attendance = data["attendance"]

    if isinstance(attendance, bool):

        return jsonify({
            "success": False,
            "error": "Attendance must be a number"
        }), 400

    try:

        result = predict_eligibility(attendance)

        return jsonify({
            "success": True,
            "message": "Eligibility prediction completed",
            "result": result
        })

    except ValueError as error:

        return jsonify({
            "success": False,
            "error": str(error)
        }), 400


# ==========================================
# INTELLIGENT CONTAINMENT
# ==========================================

@app.route("/api/containment", methods=["POST"])
def containment():

    data = request.get_json(silent=True) or {}

    affected_services = data.get("affected_services")

    allowed_services = [
        "login",
        "attendance",
        "eligibility",
        "hall_ticket"
    ]

    if not isinstance(affected_services, list):

        return jsonify({
            "success": False,
            "error": "affected_services must be a list"
        }), 400

    if any(
        not isinstance(service, str)
        or service not in allowed_services
        for service in affected_services
    ):

        return jsonify({
            "success": False,
            "error": "Invalid service name"
        }), 400

    result = run_containment(affected_services)

    return jsonify(result)


# ==========================================
# AUTOMATED RECOVERY
# ==========================================

@app.route("/api/recovery", methods=["POST"])
def recovery():

    data = request.get_json(silent=True) or {}

    fresh_records = data.get("records")

    if not isinstance(fresh_records, list):

        return jsonify({
            "success": False,
            "error": "records must be a list"
        }), 400

    result = run_recovery(fresh_records)

    status_code = 200 if result["success"] else 400

    return jsonify(result), status_code


# ==========================================
# START APPLICATION
# ==========================================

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
