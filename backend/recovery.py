
from datetime import datetime, timezone


def recover_system(services, fresh_data_valid=False):

    logs = []

    try:
        attendance = services["attendance"]

        # Restart attendance synchronization
        attendance["sync_running"] = True
        logs.append("Attendance sync restarted")

        # Simulate receiving fresh attendance data
        attendance["last_updated"] = (
            datetime.now(timezone.utc).isoformat()
        )

        attendance["data_valid"] = fresh_data_valid

        logs.append("Fresh attendance data received")

        # Validate the received data
        valid = (
            attendance["sync_running"]
            and attendance["data_valid"] is True
            and attendance["last_updated"] is not None
            and attendance["status"] == "untrusted"
        )

        if not valid:
            attendance["status"] = "untrusted"
            services["eligibility"]["status"] = "blocked"
            services["hall_ticket"]["status"] = "blocked"

            logs.append("Recovery validation failed")

            return {
                "success": False,
                "logs": logs,
                "services": services
            }

        # Restore services only after successful validation
        attendance["status"] = "healthy"
        services["eligibility"]["status"] = "healthy"
        services["hall_ticket"]["status"] = "healthy"

        logs.append("Recovery validation successful")
        logs.append("Affected services restored")

        return {
            "success": True,
            "logs": logs,
            "services": services
        }

    except (KeyError, TypeError) as error:
        return {
            "success": False,
            "message": str(error),
            "logs": logs,
            "services": services
        }
