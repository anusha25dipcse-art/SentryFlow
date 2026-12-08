
from datetime import datetime, timezone
from attendance_validator import validate_attendance


def recover_system(services, fresh_records=None):

    logs = []

    try:
        attendance = services["attendance"]

        # Step 1: Restart attendance synchronization
        attendance["sync_running"] = True
        logs.append("Attendance sync restarted")

        # Step 2: Receive fresh attendance data
        attendance["last_updated"] = (
            datetime.now(timezone.utc).isoformat()
        )

        logs.append("Fresh attendance data received")

        # Step 3: Validate attendance records
        validation = validate_attendance(fresh_records)

        attendance["data_valid"] = validation["valid"]

        if not validation["valid"]:

            attendance["status"] = "untrusted"
            services["eligibility"]["status"] = "blocked"
            services["hall_ticket"]["status"] = "blocked"

            logs.append("Attendance validation failed")

            logs.extend(validation["errors"])

            logs.append("Recovery validation failed")

            return {
                "success": False,
                "logs": logs,
                "validation": validation,
                "services": services
            }

        # Step 4: Check recovery conditions
        valid = (
            attendance["sync_running"] is True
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
                "validation": validation,
                "services": services
            }

        # Step 5: Restore affected services
        attendance["status"] = "healthy"

        services["eligibility"]["status"] = "healthy"
        services["hall_ticket"]["status"] = "healthy"

        logs.append("Recovery validation successful")
        logs.append("Affected services restored")

        return {
            "success": True,
            "logs": logs,
            "validation": validation,
            "services": services
        }

    except (KeyError, TypeError) as error:

        return {
            "success": False,
            "message": str(error),
            "logs": logs,
            "services": services
        }
