
def contain_failure(services, affected_services):

    logs = []

    # Mark attendance data as untrusted
    services["attendance"]["status"] = "untrusted"
    logs.append("Attendance data marked as untrusted")

    # Block affected services
    for service in affected_services:
        if service in services:
            services[service]["status"] = "blocked"
            logs.append(f"{service} blocked")

    logs.append("Unaffected services continue operating")

    return {
        "success": True,
        "message": "Failure successfully contained",
        "logs": logs,
        "services": services
    }
