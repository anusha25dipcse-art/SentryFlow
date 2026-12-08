
# Simulated service monitoring information

services = {
    "Attendance Service": "Failed",
    "Student Profile Service": "Healthy",
    "Result Service": "Healthy",
    "Eligibility Service": "Healthy"
}


def identify_responsible_service(failure_type):

    if failure_type == "Stale Attendance Data":
        return "Attendance Service"

    elif failure_type == "Missing Attendance Record":
        return "Attendance Service"

    elif failure_type == "Invalid Attendance Value":
        return "Attendance Service"

    else:
        return "Unknown Service"


# Display service monitoring information
print("========== SERVICE MONITORING ==========")

for service, status in services.items():
    print(service, ":", status)

# Identify responsible service
failure_type = "Stale Attendance Data"

responsible_service = identify_responsible_service(failure_type)

print("\nFailure Type:", failure_type)
print("Responsible Service:", responsible_service)
print("========================================")
