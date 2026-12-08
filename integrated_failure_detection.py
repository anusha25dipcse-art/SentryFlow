
# Import existing project functions

from simulated_attendance_api import get_simulated_attendance
from attendance_freshness import detect_attendance_failures
from service_monitor import identify_responsible_service
from service_dependencies import identify_affected_services


# Step 1: Get simulated attendance API response
data = get_simulated_attendance()

# Step 2: Detect attendance failures
result = detect_attendance_failures(
    data["last_update"],
    data["api_status"],
    data["attendance"]
)

print("\n========== INTEGRATED FAILURE REPORT ==========")

print("API Status:", data["api_status"])
print("Attendance:", data["attendance"])
print("Overall Status:", result["overall_status"])
print("Total Failures:", result["total_failures"])


# Step 3: Identify responsible service and affected services

for failure in result["failures"]:

    failure_type = failure["failure_type"]

    print("\nFailure Type:", failure_type)
    print("Severity:", failure["severity"])
    print("Reason:", failure["reason"])

    responsible_service = identify_responsible_service(
        failure_type
    )

    print("Responsible Service:", responsible_service)

    affected_services = identify_affected_services(
        responsible_service
    )

    print("Affected Dependent Services:")

    if affected_services:
        for service in affected_services:
            print("-", service)
    else:
        print("No dependent services affected.")

print("\n========== END OF REPORT ==========")
