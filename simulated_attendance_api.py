from attendance_freshness import detect_attendance_failures
from datetime import datetime, timedelta

# Simulate an attendance API response
def get_simulated_attendance():

    # Generate a timestamp that is 30 hours old
    last_update = datetime.now() - timedelta(hours=30)

    response = {
        "api_status": 200,
        "attendance": 85,
        "last_update": last_update.strftime("%Y-%m-%d %H:%M:%S")
 
    }

    return response


# Get simulated API response
data = get_simulated_attendance()

print("========== SIMULATED ATTENDANCE API ==========")
print("API Status:", data["api_status"])
print("Attendance:", data["attendance"])
print("Last Updated:", data["last_update"])
print("==============================================")
# Detect failures using the simulated API response
result = detect_attendance_failures(
    data["last_update"],
    data["api_status"],
    data["attendance"]
)

print("\n========== FAILURE DETECTION RESULT ==========")
print(result)
