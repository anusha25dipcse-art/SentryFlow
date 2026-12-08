
from datetime import datetime, timezone

# Store the current condition of each service
services = {
    "Login Service": {
        "status": "HEALTHY",
        "response_time_ms": 120,
        "last_updated": None
    },
    "Attendance Service": {
        "status": "HEALTHY",
        "response_time_ms": 150,
        "last_updated": None
    },
    "Eligibility Service": {
        "status": "HEALTHY",
        "response_time_ms": 180,
        "last_updated": None
    },
    "Hall Ticket Service": {
        "status": "HEALTHY",
        "response_time_ms": 100,
        "last_updated": None
    }
}


# Get information about all services
def get_all_services():

    current_time = datetime.now(timezone.utc).isoformat()

    result = []

    for name, details in services.items():

        result.append({
            "service_name": name,
            "status": details["status"],
            "response_time_ms": details["response_time_ms"],
            "last_updated": details["last_updated"] or current_time
        })

    return result


# Update a service condition (for testing)
def update_service(service_name, status, response_time_ms):

    if service_name not in services:
        return False

    services[service_name]["status"] = status
    services[service_name]["response_time_ms"] = response_time_ms
    services[service_name]["last_updated"] = datetime.now(timezone.utc).isoformat()

    return True


# Refresh a service timestamp after successful processing
def refresh_service(service_name):

    if service_name not in services:
        return False

    services[service_name]["last_updated"] = datetime.now(timezone.utc).isoformat()

    return True
