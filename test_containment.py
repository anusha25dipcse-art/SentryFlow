
from containment import contain_failure


def create_services():
    return {
        "login": {"status": "healthy"},
        "attendance": {"status": "failed"},
        "eligibility": {"status": "healthy"},
        "hall_ticket": {"status": "healthy"}
    }


# Test 1: Normal failure containment
print("\n--- TEST 1: NORMAL CONTAINMENT ---")

services = create_services()

result = contain_failure(
    services,
    ["eligibility", "hall_ticket"]
)

for log in result["logs"]:
    print(log)

assert services["attendance"]["status"] == "untrusted"
assert services["eligibility"]["status"] == "blocked"
assert services["hall_ticket"]["status"] == "blocked"
assert services["login"]["status"] == "healthy"

print("TEST 1 PASSED")


# Test 2: Login must remain operational
print("\n--- TEST 2: LOGIN PROTECTION ---")

assert services["login"]["status"] == "healthy"

print("Login continues operating")
print("TEST 2 PASSED")


# Test 3: Unknown service should not crash
print("\n--- TEST 3: UNKNOWN SERVICE ---")

services = create_services()

result = contain_failure(
    services,
    ["unknown_service", "eligibility"]
)

assert result["success"] is True
assert services["eligibility"]["status"] == "blocked"

print("Unknown service handled safely")
print("TEST 3 PASSED")


print("\nALL CONTAINMENT TESTS COMPLETED")
