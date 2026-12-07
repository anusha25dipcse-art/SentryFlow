
from containment import contain_failure
from recovery import recover_system


services = {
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


# Test 1: Intelligent Containment
print("\n--- CONTAINMENT TEST ---")

result = contain_failure(
    services,
    ["eligibility", "hall_ticket"]
)

for log in result["logs"]:
    print(log)


# Test 2: Automated Recovery
print("\n--- RECOVERY TEST ---")

result = recover_system(services)

for log in result["logs"]:
    print(log)


# Display final status
print("\n--- FINAL SERVICE STATUS ---")

for name, details in services.items():
    print(name, ":", details["status"])

print("\nRecovery successful:", result["success"])
