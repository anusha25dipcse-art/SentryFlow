
def check_attendance_integrity(current_records, previous_records):

    errors = []

    if not current_records:
        return {
            "valid": False,
            "errors": ["Current attendance records are empty"]
        }

    if previous_records is None:
        return {
            "valid": False,
            "errors": ["Previous attendance records are missing"]
        }

    previous_data = {
        record["student_id"]: record
        for record in previous_records
        if isinstance(record, dict) and "student_id" in record
    }

    seen_ids = set()

    for index, record in enumerate(current_records, start=1):

        if not isinstance(record, dict):
            errors.append(f"Record {index}: Invalid record format")
            continue

        student_id = record.get("student_id")

        if not student_id:
            errors.append(f"Record {index}: Student ID missing")
            continue

        if student_id in seen_ids:
            errors.append(f"Record {index}: Duplicate student ID")
            continue

        seen_ids.add(student_id)

        if "total_classes" not in record:
            errors.append(f"Record {index}: Total classes missing")
            continue

        if "attended_classes" not in record:
            errors.append(f"Record {index}: Attended classes missing")
            continue

        total = record["total_classes"]
        attended = record["attended_classes"]

        if not isinstance(total, int) or isinstance(total, bool) or total < 0:
            errors.append(f"Record {index}: Invalid total classes")
            continue

        if not isinstance(attended, int) or isinstance(attended, bool) or attended < 0:
            errors.append(f"Record {index}: Invalid attended classes")
            continue

        if attended > total:
            errors.append(f"Record {index}: Attended classes exceed total")
            continue

        old_record = previous_data.get(student_id)

        if old_record is None:
            errors.append(f"Record {index}: New student record detected")
            continue

        old_total = old_record.get("total_classes")
        old_attended = old_record.get("attended_classes")

        if (
            not isinstance(old_total, int)
            or isinstance(old_total, bool)
            or old_total < 0
            or not isinstance(old_attended, int)
            or isinstance(old_attended, bool)
            or old_attended < 0
            or old_attended > old_total
        ):
            errors.append(f"Record {index}: Previous attendance data invalid")
            continue

        if total < old_total:
            errors.append(f"Record {index}: Total classes unexpectedly decreased")

        if attended < old_attended:
            errors.append(f"Record {index}: Attendance unexpectedly decreased")

    return {
        "valid": len(errors) == 0,
        "errors": errors
    }
