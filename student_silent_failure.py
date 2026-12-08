
import pandas as pd

# 1. Read the original student dataset
df = pd.read_excel("Students_Performance_data_set.xlsx")

# Store detected problems
findings = []

# Function to record a problem
def add_finding(index, column, issue, value, severity):
    findings.append({
        "Excel Row": index + 2,
        "Column": column,
        "Problem": issue,
        "Observed Value": str(value),
        "Severity": severity
    })


# 2. Check missing skill information
skill_column = "What are the skills do you have ?"

for index in df[df[skill_column].isna()].index:
    add_finding(
        index, skill_column,
        "Missing skill information",
        "Missing", "Medium"
    )


# 3. Check attendance format and values
attendance_column = "Average attendance on class"

attendance = pd.to_numeric(
    df[attendance_column], errors="coerce"
)

# Invalid or missing attendance
for index in df[attendance.isna()].index:
    add_finding(
        index, attendance_column,
        "Missing or invalid attendance format",
        df.loc[index, attendance_column], "High"
    )

# Attendance outside valid range
for index in df[(attendance < 0) | (attendance > 100)].index:
    add_finding(
        index, attendance_column,
        "Attendance outside 0-100 range",
        df.loc[index, attendance_column], "High"
    )

# Zero attendance: flag for investigation, not confirmed failure
for index in df[attendance == 0].index:
    add_finding(
        index, attendance_column,
        "Zero attendance requires investigation",
        0, "Review"
    )


# 4. Check low attendance with high CGPA
cgpa = pd.to_numeric(
    df["What is your current CGPA?"],
    errors="coerce"
)

academic_review = df[
    (attendance < 50) & (cgpa >= 3.5)
]

for index in academic_review.index:
    add_finding(
        index,
        "Attendance and CGPA",
        "Low attendance with high CGPA - academic review",
        str(attendance[index]) + "% attendance, CGPA " + str(cgpa[index]),
        "Review"
    )


# 5. Check high credits in early semesters
semester = pd.to_numeric(
    df["Current Semester"],
    errors="coerce"
)

credits = pd.to_numeric(
    df["How many Credit did you have completed?"],
    errors="coerce"
)

credit_review = df[
    (semester <= 4) & (credits > 60)
]

for index in credit_review.index:
    add_finding(
        index,
        "Semester and completed credits",
        "More than 60 credits in semesters 1-4 - academic review",
        str(credits[index]) + " credits in semester " + str(semester[index]),
        "Review"
    )

# 4. Check whether study and social media hours exceed 24
study = pd.to_numeric(
    df["How many hour do you study daily?"], errors="coerce"
)

social = pd.to_numeric(
    df["How many hour do you spent daily in social media?"],
    errors="coerce"
)

invalid_hours = (study + social) > 24

for index in df[invalid_hours].index:
    add_finding(
        index, "Study and social media hours",
        "Combined daily hours exceed 24",
        study[index] + social[index], "High"
    )


# 5. Check duplicate records
duplicates = df[df.duplicated(keep=False)]

for index in duplicates.index:
    add_finding(
        index, "Entire student record",
        "Duplicate student record",
        "Duplicate", "Medium"
    )


# 6. Display results
print("\n========== STUDENT DATA CHECK REPORT ==========")
print("Total student records:", len(df))
print("Total problems found:", len(findings))

if findings:
    report = pd.DataFrame(findings)

    print("\nDetected problems:")
    print(report.to_string(index=False))

    # Save the report
    report.to_csv("student_silent_failure_report.csv", index=False)

    print("\nReport saved as student_silent_failure_report.csv")

else:
    print("\nNo problems detected.")
