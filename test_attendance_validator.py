
from attendance_validator import validate_attendance

# Test 1: Valid attendance
print("\n--- TEST 1: VALID DATA ---")

valid_records = [
    {"student_id": "STU001", "total_classes": 100, "attended_classes": 90},
    {"student_id": "STU002", "total_classes": 100, "attended_classes": 75}
]

result = validate_attendance(valid_records)
print(result)
assert result["valid"] is True
print("TEST 1 PASSED")


# Test 2: Invalid attendance
print("\n--- TEST 2: INVALID DATA ---")

invalid_records = [
    {"student_id": "STU003", "total_classes": 100, "attended_classes": 120}
]

result = validate_attendance(invalid_records)
print(result)
assert result["valid"] is False
print("TEST 2 PASSED")


# Test 3: Duplicate student ID
print("\n--- TEST 3: DUPLICATE DATA ---")

duplicate_records = [
    {"student_id": "STU004", "total_classes": 100, "attended_classes": 80},
    {"student_id": "STU004", "total_classes": 100, "attended_classes": 70}
]

result = validate_attendance(duplicate_records)
print(result)
assert result["valid"] is False
print("TEST 3 PASSED")


# Test 4: Empty attendance
print("\n--- TEST 4: EMPTY DATA ---")

result = validate_attendance([])
print(result)
assert result["valid"] is False
print("TEST 4 PASSED")

print("\nALL ATTENDANCE VALIDATION TESTS COMPLETED")
