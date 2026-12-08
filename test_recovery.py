
from containment import contain_failure
from recovery import recover_system


def create_services():
    return {
        "login": {"status": "healthy"},

        "attendance": {
            "status": "untrusted",
            "sync_running": False,
            "last_updated": None,
            "data_valid": False
        },

        "eligibility": {"status": "healthy"},
        "hall_ticket": {"status": "healthy"}
    }


# TEST 1: Successful Recovery
print("\n--- SUCCESSFUL RECOVERY TEST ---")

services = create_services()

contain_failure(services, ["eligibility", "hall_ticket"])

valid_records = [
    {
        "student_id": "STU001",
        "total_classes": 100,
        "attended_classes": 90
    },
    {
        "student_id": "STU002",
        "total_classes": 100,
        "attended_classes": 75
    }
]

result = recover_system(services, valid_records)

for log in result["logs"]:
    print(log)

assert result["success"] is True
assert services["attendance"]["status"] == "healthy"
assert services["eligibility"]["status"] == "healthy"
assert services["hall_ticket"]["status"] == "healthy"

print("TEST 1 PASSED")


# TEST 2: Invalid Attendance
print("\n--- INVALID ATTENDANCE TEST ---")

services = create_services()

contain_failure(services, ["eligibility", "hall_ticket"])

invalid_records = [
    {
        "student_id": "STU003",
        "total_classes": 50,
        "attended_classes": 70
    }
]

result = recover_system(services, invalid_records)

for log in result["logs"]:
    print(log)

assert result["success"] is False
assert services["attendance"]["status"] == "untrusted"
assert services["eligibility"]["status"] == "blocked"
assert services["hall_ticket"]["status"] == "blocked"

print("TEST 2 PASSED")


# TEST 3: Duplicate Student IDs
print("\n--- DUPLICATE ATTENDANCE TEST ---")

services = create_services()

contain_failure(services, ["eligibility", "hall_ticket"])

duplicate_records = [
    {
        "student_id": "STU004",
        "total_classes": 100,
        "attended_classes": 80
    },
    {
        "student_id": "STU004",
        "total_classes": 100,
        "attended_classes": 75
    }
]

result = recover_system(services, duplicate_records)

for log in result["logs"]:
    print(log)

assert result["success"] is False
assert services["eligibility"]["status"] == "blocked"
assert services["hall_ticket"]["status"] == "blocked"

print("TEST 3 PASSED")

print("\nALL RECOVERY INTEGRATION TESTS COMPLETED")
