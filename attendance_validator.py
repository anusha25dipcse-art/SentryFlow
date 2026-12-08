
def validate_attendance(records):

    errors = []
    seen_ids = set()

    if not records:
        return {
            "valid": False,
            "errors": ["Attendance records are empty"]
        }

    for index, record in enumerate(records, start=1):

        if "student_id" not in record:
            errors.append(f"Record {index}: Student ID missing")
            continue

        if "total_classes" not in record:
            errors.append(f"Record {index}: Total classes missing")
            continue

        if "attended_classes" not in record:
            errors.append(f"Record {index}: Attended classes missing")
            continue

        student_id = record["student_id"]
        total = record["total_classes"]
        attended = record["attended_classes"]

        if not student_id:
            errors.append(f"Record {index}: Student ID is empty")
            continue

        if student_id in seen_ids:
            errors.append(f"Record {index}: Duplicate student ID")
        else:
            seen_ids.add(student_id)

        if not isinstance(total, int) or isinstance(total, bool) or total < 0:
            errors.append(f"Record {index}: Invalid total classes")
            continue

        if not isinstance(attended, int) or isinstance(attended, bool) or attended < 0:
            errors.append(f"Record {index}: Invalid attended classes")
            continue

        if attended > total:
            errors.append(f"Record {index}: Attended classes exceed total classes")

    return {
        "valid": len(errors) == 0,
        "errors": errors
    }
