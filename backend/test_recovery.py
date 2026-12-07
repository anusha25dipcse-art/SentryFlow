
from containment import contain_failure
from recovery import recover_system


def create_services():

    return {
        "login": {
            "status": "healthy"
        },

        "attendance": {
            "status": "failed",
            "sync_running": False,
            "last_updated": None,
            "data_valid": False
        },

        "eligibility": {
            "status": "healthy"
        },

        "hall_ticket": {
            "status": "healthy"
        }
    }


# TEST 1: Successful Recovery
print("\n--- SUCCESSFUL RECOVERY TEST ---")

services = create_services()

contain_failure(
    services,
    ["eligibility", "hall_ticket"]
)

result = recover_system(
    services,
    fresh_data_valid=True
)

for log in result["logs"]:
    print(log)

print("\nFinal status:")

for name, details in services.items():
    print(name, ":", details["status"])

print("Recovery successful:", result["success"])


# TEST 2: Failed Recovery
print("\n--- FAILED RECOVERY TEST ---")

services = create_services()

contain_failure(
    services,
    ["eligibility", "hall_ticket"]
)

result = recover_system(
    services,
    fresh_data_valid=False
)

for log in result["logs"]:
    print(log)

print("\nFinal status:")

for name, details in services.items():
    print(name, ":", details["status"])

print("Recovery successful:", result["success"])
