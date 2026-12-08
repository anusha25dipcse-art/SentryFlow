
from attendance_integrity import check_attendance_integrity


# TEST 1: Valid attendance data
previous_records = [
    {"student_id": "S001", "total_classes": 20, "attended_classes": 18},
    {"student_id": "S002", "total_classes": 20, "attended_classes": 15}
]

current_records = [
    {"student_id": "S001", "total_classes": 21, "attended_classes": 19},
    {"student_id": "S002", "total_classes": 21, "attended_classes": 16}
]

result = check_attendance_integrity(current_records, previous_records)

print("\n--- TEST 1: VALID DATA ---")
print(result)
assert result["valid"] is True
print("TEST 1 PASSED")


# TEST 2: Attendance unexpectedly decreased
current_records = [
    {"student_id": "S001", "total_classes": 21, "attended_classes": 17}
]

result = check_attendance_integrity(current_records, previous_records)

print("\n--- TEST 2: ATTENDANCE DECREASED ---")
print(result)
assert result["valid"] is False
print("TEST 2 PASSED")


# TEST 3: Duplicate student ID
current_records = [
    {"student_id": "S001", "total_classes": 21, "attended_classes": 19},
    {"student_id": "S001", "total_classes": 21, "attended_classes": 18}
]

result = check_attendance_integrity(current_records, previous_records)

print("\n--- TEST 3: DUPLICATE STUDENT ---")
print(result)
assert result["valid"] is False
print("TEST 3 PASSED")


# TEST 4: Missing previous records
result = check_attendance_integrity(current_records, None)

print("\n--- TEST 4: MISSING PREVIOUS DATA ---")
print(result)
assert result["valid"] is False
print("TEST 4 PASSED")


print("\nALL ATTENDANCE INTEGRITY TESTS COMPLETED")
