from datetime import datetime, timezone

from flask import Flask, jsonify, request
from flask_cors import CORS
from apscheduler.schedulers.background import BackgroundScheduler

from services import get_all_services, update_service, services
from detector import detect_failures

from database import (
    init_db,
    save_incidents,
    get_all_incidents,
    resolve_incidents,
    authenticate_student,
    get_student_attendance,
    get_all_attendance_records,
    get_attendance_history,
    update_attendance_record,
    get_connection
)

from integration import (
    run_attendance_validation,
    run_attendance_integrity,
    run_containment,
    run_recovery
)

from eligibility_predictor import predict_eligibility


app = Flask(__name__)
CORS(app)

init_db()


# =====================================================
# RECOVERY COMPARISON
# =====================================================

recovery_comparison = {
    "before": None,
    "after": None,
    "last_recovery": None
}


# =====================================================
# THREE STUDENT DEMO PROFILES
# =====================================================

SILENT_SYNC_PROFILES = {
    "STU001": {
        "name": "Aarav Sharma",
        "old_total": 20,
        "old_attended": 18,
        "new_total": 20,
        "new_attended": 19
    },

    "STU002": {
        "name": "Diya Patel",
        "old_total": 20,
        "old_attended": 13,
        "new_total": 20,
        "new_attended": 16
    },

    "STU003": {
        "name": "Ishaan Rao",
        "old_total": 20,
        "old_attended": 15,
        "new_total": 20,
        "new_attended": 17
    }
}


# =====================================================
# SILENT SYNC DEMO STATE
# =====================================================

silent_sync_demo = {
    "active": False,
    "student_id": "STU002",
    "source_record": None,
    "api_status": None,
    "detected": False,
    "contained": False,
    "recovered": False
}


# =====================================================
# SERVICE DEPENDENCIES
# =====================================================

SERVICE_DEPENDENCIES = {
    "Login Service": [],
    "Attendance Service": ["Login Service"],
    "Eligibility Service": ["Attendance Service"],
    "Hall Ticket Service": [
        "Attendance Service",
        "Eligibility Service"
    ]
}


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def get_service_snapshot():

    result = []

    for name, details in services.items():

        result.append({
            "service_name": name,
            "status": details["status"],
            "response_time_ms": details["response_time_ms"],
            "last_updated": details["last_updated"]
        })

    return result


def automatic_containment():

    if services["Attendance Service"]["status"] != "FAILED":
        return None

    result = run_containment([
        "eligibility",
        "hall_ticket"
    ])

    return {
        "success": result["success"],
        "message": result["message"],
        "logs": result["logs"],
        "services": get_service_snapshot()
    }


def get_silent_sync_status():

    student_id = silent_sync_demo["student_id"]

    student = get_student_attendance(student_id)

    return {
        "active": silent_sync_demo["active"],
        "student_id": student_id,
        "student": student,
        "source_record": silent_sync_demo["source_record"],
        "api_status": silent_sync_demo["api_status"],
        "detected": silent_sync_demo["detected"],
        "contained": silent_sync_demo["contained"],
        "recovered": silent_sync_demo["recovered"]
    }


# =====================================================
# BASIC ROUTES
# =====================================================

@app.route("/")
def home():

    return jsonify({
        "message": "Welcome to SentryFlow",
        "status": "Running"
    })


@app.route("/api/health")
def health():

    return jsonify({
        "status": "healthy",
        "project": "SentryFlow"
    })


@app.route("/api/services")
def get_services():

    return jsonify(get_all_services())


@app.route("/api/dependencies")
def dependencies():

    return jsonify(SERVICE_DEPENDENCIES)


# =====================================================
# STUDENT LOGIN
# =====================================================

@app.route("/api/student/login", methods=["POST"])
def student_login():

    data = request.get_json(silent=True) or {}

    student_id = data.get("student_id", "")
    password = data.get("password", "")

    if not isinstance(student_id, str) or not isinstance(password, str):

        return jsonify({
            "success": False,
            "error": "Student ID and password are required"
        }), 400

    if services["Login Service"]["status"] != "HEALTHY":

        return jsonify({
            "success": False,
            "error": "Login Service is unavailable"
        }), 423

    student = authenticate_student(student_id, password)

    if not student:

        return jsonify({
            "success": False,
            "error": "Invalid Student ID or password"
        }), 401

    return jsonify({
        "success": True,
        "message": "Login successful",
        "student": student
    })


# =====================================================
# STUDENT DATABASE
# =====================================================

@app.route("/api/students")
def get_students():

    connection = get_connection()

    try:

        rows = connection.execute("""
            SELECT
                s.student_id,
                s.full_name,
                s.department,
                s.semester,
                a.total_classes,
                a.attended_classes
            FROM students s
            JOIN attendance_records a
            ON s.student_id = a.student_id
            ORDER BY s.student_id
        """).fetchall()

        result = []

        for row in rows:

            total = row["total_classes"]
            attended = row["attended_classes"]

            percentage = (
                round(attended / total * 100, 2)
                if total else 0
            )

            result.append({
                "student_id": row["student_id"],
                "full_name": row["full_name"],
                "department": row["department"],
                "semester": row["semester"],
                "total_classes": total,
                "attended_classes": attended,
                "attendance_percentage": percentage
            })

        return jsonify(result)

    finally:
        connection.close()


@app.route("/api/students/<student_id>")
def get_student(student_id):

    student = get_student_attendance(student_id)

    if not student:

        return jsonify({
            "success": False,
            "error": "Student not found"
        }), 404

    return jsonify({
        "success": True,
        "student": student
    })


@app.route("/api/students/<student_id>/attendance/history")
def get_student_history(student_id):

    student = get_student_attendance(student_id)

    if not student:

        return jsonify({
            "success": False,
            "error": "Student not found"
        }), 404

    return jsonify(get_attendance_history(student_id))


@app.route("/api/attendance/records")
def attendance_records():

    return jsonify(get_all_attendance_records())


# =====================================================
# SILENT SYNCHRONIZATION DEMO - START
# =====================================================

@app.route("/api/demo/silent-sync/start", methods=["POST"])
def start_silent_sync_demo():

    data = request.get_json(silent=True) or {}

    # Default to Diya when no student is selected.
    student_id = data.get("student_id", "STU002")

    if student_id not in SILENT_SYNC_PROFILES:

        return jsonify({
            "success": False,
            "error": "Select STU001, STU002 or STU003."
        }), 400

    profile = SILENT_SYNC_PROFILES[student_id]

    student = get_student_attendance(student_id)

    if not student:

        return jsonify({
            "success": False,
            "error": "Student not found."
        }), 404

    # Restore selected student's original demo attendance.
    update_attendance_record(
        student_id,
        profile["old_total"],
        profile["old_attended"],
        event_type="DEMO_RESET"
    )

    # Latest simulated source record.
    source_record = {
        "student_id": student_id,
        "total_classes": profile["new_total"],
        "attended_classes": profile["new_attended"],
        "attendance_percentage": round(
            profile["new_attended"] / profile["new_total"] * 100,
            2
        ),
        "source_version": "SOURCE-V2",
        "source_updated_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    # Start with all services healthy.
    for name in services:

        update_service(
            name,
            "HEALTHY",
            services[name]["response_time_ms"]
        )

    silent_sync_demo.update({
        "active": True,
        "student_id": student_id,
        "source_record": source_record,
        "api_status": 200,
        "detected": False,
        "contained": False,
        "recovered": False
    })

    recovery_comparison["before"] = None
    recovery_comparison["after"] = None
    recovery_comparison["last_recovery"] = None

    return jsonify({
        "success": True,
        "message": (
            "Simulated API returned HTTP 200, "
            "but the database was not updated."
        ),
        "student": profile["name"],
        "student_id": student_id,
        "api_status": 200,
        "database_updated": False,
        "database_attendance": (
            f'{profile["old_attended"]}/{profile["old_total"]}'
        ),
        "source_attendance": (
            f'{profile["new_attended"]}/{profile["new_total"]}'
        ),
        "source_record": source_record
    }), 200


# =====================================================
# SILENT SYNC SOURCE
# =====================================================

@app.route("/api/demo/silent-sync/source")
def get_silent_sync_source():

    if not silent_sync_demo["active"]:

        return jsonify({
            "success": False,
            "error": "Start the silent sync demo first."
        }), 400

    return jsonify({
        "success": True,
        "source_record": silent_sync_demo["source_record"]
    })


# =====================================================
# SILENT SYNC STATUS
# =====================================================

@app.route("/api/demo/silent-sync/status")
def silent_sync_status():

    return jsonify(get_silent_sync_status())


# =====================================================
# SILENT SYNC FRESHNESS DETECTION
# =====================================================

@app.route(
    "/api/demo/silent-sync/freshness",
    methods=["GET"]
)
def check_silent_sync_freshness():

    if not silent_sync_demo["active"]:

        return jsonify({
            "success": False,
            "error": "Start the silent sync demo first."
        }), 400

    student_id = silent_sync_demo["student_id"]
    source = silent_sync_demo["source_record"]

    database_record = get_student_attendance(student_id)

    if not database_record:

        return jsonify({
            "success": False,
            "error": "Student record not found."
        }), 404

    database_attended = database_record["attended_classes"]
    database_total = database_record["total_classes"]

    is_stale = (
        database_attended != source["attended_classes"]
        or database_total != source["total_classes"]
    )

    silent_sync_demo["detected"] = is_stale

    return jsonify({
        "success": True,
        "stale_data_detected": is_stale,
        "student_id": student_id,
        "api_status": 200,
        "database_record": {
            "attended_classes": database_attended,
            "total_classes": database_total
        },
        "source_record": source,
        "message": (
            "STALE DATA DETECTED: API returned HTTP 200, "
            "but database data does not match the latest source."
            if is_stale
            else "Database matches the source record."
        )
    })


# =====================================================
# SILENT SYNC CONTAINMENT
# =====================================================

@app.route(
    "/api/demo/silent-sync/contain",
    methods=["POST"]
)
def contain_silent_sync_demo():

    if not silent_sync_demo["detected"]:

        return jsonify({
            "success": False,
            "error": "Check data freshness before containment."
        }), 400

    recovery_comparison["before"] = get_service_snapshot()

    # Mark attendance untrusted and block dependent services.
    result = run_containment([
        "eligibility",
        "hall_ticket"
    ])

    silent_sync_demo["contained"] = result["success"]

    return jsonify({
        **result,
        "message": (
            "Attendance data marked untrusted. "
            "Eligibility and Hall Ticket services blocked."
        ),
        "services_snapshot": get_service_snapshot()
    })


# =====================================================
# SILENT SYNC RECOVERY VALIDATION
# =====================================================

@app.route(
    "/api/demo/silent-sync/validate",
    methods=["GET"]
)
def validate_silent_sync_recovery():

    if not silent_sync_demo["recovered"]:

        return jsonify({
            "success": False,
            "error": "Recover the system before validation."
        }), 400

    student_id = silent_sync_demo["student_id"]
    source = silent_sync_demo["source_record"]

    student = get_student_attendance(student_id)

    if not student:

        return jsonify({
            "success": False,
            "error": "Student record not found."
        }), 404

    matches = (
        student["attended_classes"] == source["attended_classes"]
        and student["total_classes"] == source["total_classes"]
    )

    services_healthy = all(
        services[name]["status"] == "HEALTHY"
        for name in [
            "Attendance Service",
            "Eligibility Service",
            "Hall Ticket Service"
        ]
    )

    valid = matches and services_healthy

    return jsonify({
        "success": valid,
        "data_validated": matches,
        "services_restored": services_healthy,
        "student_id": student_id,
        "database_attendance": {
            "attended_classes": student["attended_classes"],
            "total_classes": student["total_classes"],
            "attendance_percentage": student["attendance_percentage"]
        },
        "message": (
            "Recovery validated. Data matches the source and services are healthy."
            if valid
            else "Recovery validation failed. Check data and service status."
        )
    }), (200 if valid else 400)


# =====================================================
# FAILURE MONITORING
# =====================================================

@app.route("/api/monitor", methods=["GET"])
def monitor():

    service_list = get_all_services()
    all_incidents = []

    for service in service_list:

        service_name = service["service_name"]

        incidents = detect_failures([service])

        active_issues = [
            incident["issue"]
            for incident in incidents
        ]

        if incidents:
            save_incidents(incidents)

        resolve_incidents(service_name, active_issues)

        all_incidents.extend(incidents)

    containment_result = automatic_containment()

    return jsonify({
        "message": "Monitoring completed",
        "services_checked": len(service_list),
        "incidents_detected": len(all_incidents),
        "incidents": all_incidents,
        "containment": containment_result,
        "services": get_service_snapshot()
    })


# =====================================================
# INCIDENTS
# =====================================================

@app.route("/api/incidents")
def incidents():

    records = get_all_incidents()
    result = []

    for record in records:

        result.append({
            "id": record["id"],
            "service_name": record["service_name"],
            "issue": record["issue"],
            "message": record["message"],
            "severity": record["severity"],
            "timestamp": record["timestamp"],
            "status": record["status"]
        })

    return jsonify(result)


# =====================================================
# SERVICE FAILURE SIMULATION
# =====================================================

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

    if (
        service_name == "Attendance Service"
        and status == "FAILED"
    ):

        recovery_comparison["before"] = get_service_snapshot()
        recovery_comparison["after"] = None
        recovery_comparison["last_recovery"] = None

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
        "success": True,
        "message": "Service updated",
        "service": service_name,
        "status": status
    })


# =====================================================
# ATTENDANCE VALIDATION
# =====================================================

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


# =====================================================
# ATTENDANCE INTEGRITY
# =====================================================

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


# =====================================================
# STUDENT ELIGIBILITY PREDICTION
# =====================================================

@app.route("/api/eligibility/predict", methods=["POST"])
def eligibility_prediction():

    data = request.get_json(silent=True) or {}

    student_id = data.get("student_id")

    if services["Attendance Service"]["status"] != "HEALTHY":

        return jsonify({
            "success": False,
            "blocked": True,
            "error": (
                "Prediction blocked: Attendance Service is unavailable."
            )
        }), 423

    if services["Eligibility Service"]["status"] != "HEALTHY":

        return jsonify({
            "success": False,
            "blocked": True,
            "error": "Eligibility Service is blocked."
        }), 423

    if student_id:

        student = get_student_attendance(student_id)

        if not student:

            return jsonify({
                "success": False,
                "error": "Student not found"
            }), 404

        attendance = student["attendance_percentage"]

    else:

        attendance = data.get("attendance")
        student = None

    if attendance is None or isinstance(attendance, bool):

        return jsonify({
            "success": False,
            "error": "A valid student ID is required"
        }), 400

    try:

        result = predict_eligibility(attendance)

        if student:

            result["student"] = {
                "student_id": student["student_id"],
                "full_name": student["full_name"]
            }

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


# =====================================================
# GENERAL CONTAINMENT
# =====================================================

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

    return jsonify({
        **result,
        "services_snapshot": get_service_snapshot()
    })


# =====================================================
# AUTOMATED RECOVERY
# =====================================================

@app.route("/api/recovery", methods=["POST"])
def recovery():

    data = request.get_json(silent=True) or {}

    fresh_records = data.get("records")

    # Silent-sync demo recovery.
    if (
        silent_sync_demo["active"]
        and silent_sync_demo["detected"]
        and silent_sync_demo["contained"]
    ):

        if not silent_sync_demo["source_record"]:

            return jsonify({
                "success": False,
                "error": "Latest source record is missing."
            }), 400

        fresh_records = get_all_attendance_records()

        source = silent_sync_demo["source_record"]
        selected_student_id = silent_sync_demo["student_id"]

        replacement_found = False

        for record in fresh_records:

            if record.get("student_id") == silent_sync_demo["student_id"]:

                record["total_classes"] = source["total_classes"]
                record["attended_classes"] = source["attended_classes"]

                replacement_found = True
                break

        if not replacement_found:

            return jsonify({
                "success": False,
                "error": "Selected student's attendance record was not found."
            }), 404

    # Normal recovery.
    if fresh_records is None:
        fresh_records = get_all_attendance_records()

    if not isinstance(fresh_records, list):

        return jsonify({
            "success": False,
            "error": "records must be a list"
        }), 400

    if recovery_comparison["before"] is None:
        recovery_comparison["before"] = get_service_snapshot()

    result = run_recovery(fresh_records)

    if result["success"]:

        for record in fresh_records:

            student_id = record.get("student_id")
            total = record.get("total_classes")
            attended = record.get("attended_classes")

            if (
                student_id
                and isinstance(total, int)
                and not isinstance(total, bool)
                and isinstance(attended, int)
                and not isinstance(attended, bool)
                and total > 0
                and 0 <= attended <= total
            ):

                update_attendance_record(
                    student_id,
                    total,
                    attended,
                    event_type="RECOVERY_VALIDATED"
                )

        if (
            silent_sync_demo["active"]
            and silent_sync_demo["detected"]
            and silent_sync_demo["contained"]
        ):

            silent_sync_demo["recovered"] = True

    recovery_comparison["after"] = (
        get_service_snapshot()
        if result["success"] else None
    )

    recovery_comparison["last_recovery"] = (
        datetime.now(timezone.utc).isoformat()
    )

    return jsonify({
        **result,
        "before": recovery_comparison["before"],
        "after": recovery_comparison["after"],
        "services_snapshot": get_service_snapshot(),
        "last_recovery": recovery_comparison["last_recovery"],
        "silent_sync": get_silent_sync_status()
    }), (200 if result["success"] else 400)


# =====================================================
# RECOVERY COMPARISON
# =====================================================

@app.route("/api/recovery/comparison")
def recovery_status_comparison():

    return jsonify(recovery_comparison)


# =====================================================
# RESET DEMO
# =====================================================

@app.route("/api/demo/reset", methods=["POST"])
def reset_demo():

    # Restore the currently selected student's original attendance.
    reset_student_id = silent_sync_demo["student_id"]

    profile = SILENT_SYNC_PROFILES.get(reset_student_id)

    if profile:

        update_attendance_record(
            reset_student_id,
            profile["old_total"],
            profile["old_attended"],
            event_type="DEMO_RESET"
        )

    # Restore all services.
    for name in services:

        update_service(
            name,
            "HEALTHY",
            services[name]["response_time_ms"]
        )

    recovery_comparison["before"] = None
    recovery_comparison["after"] = None
    recovery_comparison["last_recovery"] = None

    silent_sync_demo.update({
        "active": False,
        "student_id": "STU002",
        "source_record": None,
        "api_status": None,
        "detected": False,
        "contained": False,
        "recovered": False
    })

    return jsonify({
        "success": True,
        "message": "Demo reset successfully.",
        "services": get_service_snapshot()
    })


# =====================================================
# START SERVER
# =====================================================

if __name__ == "__main__":

    print("Starting SentryFlow Backend...")

    scheduler = BackgroundScheduler()

    scheduler.add_job(
        automatic_containment,
        trigger="interval",
        seconds=10,
        id="sentryflow_monitoring"
    )

    scheduler.start()

    print("Automatic monitoring started")

    try:

        app.run(
            host="127.0.0.1",
            port=5000,
            debug=False
        )

    finally:

        scheduler.shutdown()
