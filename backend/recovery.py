
from datetime import datetime, timezone


def recover_system(services):

    logs = []

    try:
        attendance = services["attendance"]

        # Restart simulated attendance sync
        attendance["sync_running"] = True
        logs.append("Attendance sync restarted")

        # Receive fresh data
        attendance["last_updated"] = (
            datetime.now(timezone.utc).isoformat()
        )
        logs.append("Fresh attendance data received")

        # Validate data
        valid = (
            attendance["sync_running"]
            and attendance["data_valid"]
            and attendance["last_updated"] is not None
        )

        if valid:
            attendance["status"] = "healthy"
            services["eligibility"]["status"] = "healthy"
            services["hall_ticket"]["status"] = "healthy"

            logs.append("Recovery validation successful")

            return {
                "success": True,
                "logs": logs,
                "services": services
            }

        logs.append("Recovery validation failed")

        return {
            "success": False,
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
