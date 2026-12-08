
from containment import contain_failure
from recovery import recover_system
from attendance_validator import validate_attendance
from attendance_integrity import check_attendance_integrity

# Map existing SentryFlow service names to Anusha's service names
SERVICE_MAP = {
    "login": "Login Service",
    "attendance": "Attendance Service",
    "eligibility": "Eligibility Service",
    "hall_ticket": "Hall Ticket Service"
}


def convert_services():
    from services import services as original_services

    converted = {}

    for key, original_name in SERVICE_MAP.items():
        details = original_services[original_name]

        converted[key] = {
            "status": details["status"].lower(),
            "response_time_ms": details["response_time_ms"],
            "last_updated": details["last_updated"]
        }

    return converted


def apply_services(converted):
    from services import services as original_services

    for key, original_name in SERVICE_MAP.items():
        if key in converted:
            original_services[original_name]["status"] = (
                converted[key]["status"].upper()
            )


def run_attendance_validation(records):
    return validate_attendance(records)


def run_attendance_integrity(current_records, previous_records):
    return check_attendance_integrity(
        current_records,
        previous_records
    )


def run_containment(affected_services):
    converted = convert_services()

    result = contain_failure(
        converted,
        affected_services
    )

    apply_services(result["services"])

    return result


def run_recovery(fresh_records):
    converted = convert_services()

    result = recover_system(
        converted,
        fresh_records
    )

    apply_services(result["services"])

    return result
