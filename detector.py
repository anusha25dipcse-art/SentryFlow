
from datetime import datetime, timezone

# Detection thresholds
MAX_RESPONSE_TIME = 1000  # milliseconds
MAX_STALE_TIME = 60       # seconds


def detect_failures(service_list):

    incidents = []

    current_time = datetime.now(timezone.utc)

    for service in service_list:

        name = service["service_name"]
        status = service["status"]
        response_time = service["response_time_ms"]
        last_updated = service["last_updated"]

        # Rule 1: Detect service failure
        if status != "HEALTHY":

            incidents.append({
                "service": name,
                "issue": "SERVICE_FAILURE",
                "message": f"{name} is not healthy",
                "severity": "HIGH"
            })

        # Rule 2: Detect slow response
        if response_time > MAX_RESPONSE_TIME:

            incidents.append({
                "service": name,
                "issue": "SLOW_RESPONSE",
                "message": f"{name} is responding slowly",
                "severity": "MEDIUM"
            })

        # Rule 3: Detect stale data
        if last_updated:

            updated_time = datetime.fromisoformat(last_updated)

            time_difference = (
                current_time - updated_time
            ).total_seconds()

            if time_difference > MAX_STALE_TIME:

                incidents.append({
                    "service": name,
                    "issue": "STALE_DATA",
                    "message": f"{name} has not updated recently",
                    "severity": "HIGH"
                })

    return incidents
