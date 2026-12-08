
from datetime import datetime, timedelta

# Acceptable attendance update delay
FRESHNESS_THRESHOLD = 24  # hours


def check_attendance_freshness(last_update, api_status):

    # Check whether timestamp is missing
    if not last_update:
        return {
            "failure_detected": True,
            "failure_type": "Missing Attendance Timestamp",
            "severity": "High",
            "api_status": api_status,
            "reason": "Attendance update timestamp is missing."
        }

    # Convert timestamp into datetime
    try:
        last_update = datetime.strptime(
            last_update, "%Y-%m-%d %H:%M:%S"
        )
    except ValueError:
        return {
            "failure_detected": True,
            "failure_type": "Invalid Attendance Timestamp",
            "severity": "High",
            "api_status": api_status,
            "reason": "Attendance timestamp has an invalid format."
        }

    # Get current time
    current_time = datetime.now()

    # Check whether timestamp is in the future
    if last_update > current_time:
        return {
            "failure_detected": True,
            "failure_type": "Invalid Future Timestamp",
            "severity": "High",
            "api_status": api_status,
            "reason": "Attendance timestamp is in the future."
        }

    # Calculate data age
    data_age = current_time - last_update

    # Detect outdated attendance
    if data_age > timedelta(hours=FRESHNESS_THRESHOLD):
        return {
            "failure_detected": True,
            "failure_type": "Stale Attendance Data",
            "severity": "High",
            "api_status": api_status,
            "reason": "Attendance was not updated within 24 hours."
        }

    return {
        "failure_detected": False,
        "failure_type": "None",
        "severity": "None",
        "api_status": api_status,
        "reason": "Attendance data is up to date."
    }


# Check attendance record validity
def check_attendance_record(attendance):

    if attendance is None:
        return {
            "failure_detected": True,
            "failure_type": "Missing Attendance Record",
            "severity": "High",
            "reason": "Attendance value is missing."
        }

    if attendance < 0 or attendance > 100:
        return {
            "failure_detected": True,
            "failure_type": "Invalid Attendance Value",
            "severity": "High",
            "reason": "Attendance must be between 0 and 100."
        }

    return {
        "failure_detected": False,
        "failure_type": "None",
        "severity": "None",
        "reason": "Attendance record is valid."
    }


# Combined attendance failure detection
def detect_attendance_failures(last_update, api_status, attendance):

    freshness_result = check_attendance_freshness(
        last_update, api_status
    )

    record_result = check_attendance_record(attendance)

    failures = []

    if freshness_result["failure_detected"]:
        failures.append(freshness_result)

    if record_result["failure_detected"]:
        failures.append(record_result)

    return {
        "total_failures": len(failures),
        "failures": failures,
        "overall_status": "Failure Detected" if failures else "Healthy"
    }


# Run test cases only when this file is executed directly
if __name__ == "__main__":

    # TEST 1: Old timestamp
    result = check_attendance_freshness(
        "2026-12-05 10:00:00", 200
    )
    print("OLD TIMESTAMP TEST:")
    print(result)

    # TEST 2: Fresh timestamp
    result = check_attendance_freshness(
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"), 200
    )
    print("\nFRESH TIMESTAMP TEST:")
    print(result)

    # TEST 3: Missing timestamp
    result = check_attendance_freshness(None, 200)
    print("\nMISSING TIMESTAMP TEST:")
    print(result)

    # TEST 4: Invalid timestamp
    result = check_attendance_freshness("07-12-2026", 200)
    print("\nINVALID TIMESTAMP TEST:")
    print(result)

    # TEST 5: Missing attendance
    print("\nMISSING ATTENDANCE TEST:")
    print(check_attendance_record(None))

    # TEST 6: Invalid attendance
    print("\nINVALID ATTENDANCE TEST:")
    print(check_attendance_record(110))

    # TEST 7: Valid attendance
    print("\nVALID ATTENDANCE TEST:")
    print(check_attendance_record(85))

    # TEST 8: Combined failure detection
    print("\nCOMBINED ATTENDANCE FAILURE TEST:")
    result = detect_attendance_failures(
        "2026-12-05 10:00:00", 200, 110
    )
    print(result)

    # TEST 9: Healthy attendance
    print("\nHEALTHY ATTENDANCE TEST:")
    result = detect_attendance_failures(
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        200,
        85
    )
    print(result)

    # FINAL FAILURE DETECTION REPORT
    print("\n========== SENTRYFLOW FAILURE REPORT ==========")

    result = detect_attendance_failures(
        "2026-12-05 10:00:00", 200, 110
    )

    print("Overall Status:", result["overall_status"])
    print("Total Failures:", result["total_failures"])

    for failure in result["failures"]:
        print("--------------------------------")
        print("Failure Type:", failure["failure_type"])
        print("Severity:", failure["severity"])
        print("Reason:", failure["reason"])
        print("API Status:", failure.get("api_status", "Not Applicable"))

    print("===============================================")
