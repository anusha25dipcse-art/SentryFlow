
# Simulated service dependency information

service_dependencies = {
    "Attendance Service": [],
    "Eligibility Service": ["Attendance Service"],
    "Student Dashboard": ["Attendance Service", "Eligibility Service"],
    "Result Service": []
}


def identify_affected_services(failed_service):

    affected_services = []

    for service, dependencies in service_dependencies.items():

        if failed_service in dependencies:
            affected_services.append(service)

    return affected_services


# Simulate an Attendance Service failure
failed_service = "Attendance Service"

affected = identify_affected_services(failed_service)

print("========== SERVICE DEPENDENCY REPORT ==========")

print("Failed Service:", failed_service)

if affected:
    print("\nAffected Dependent Services:")

    for service in affected:
        print("-", service)
else:
    print("\nNo dependent services affected.")

print("===============================================")
