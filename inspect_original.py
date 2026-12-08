
import pandas as pd

file_path = "Students_Academic_ Performance_Evaluation_Dataset/Students_Performance_data_set.xlsx"

df = pd.read_excel(file_path)

print("Dataset loaded successfully!")
print("Shape:", df.shape)

print("\nColumn Names:")
print(df.columns.tolist())

print("\nFirst 5 Records:")
print(df.head())

print("\nMissing Values:")
print(df.isnull().sum())

print("\nAttendance Data Types:")
print(df["Average attendance on class"].dtype)

print("\nAttendance Unique Values:")
print(sorted(df["Average attendance on class"].astype(str).unique()))

print("\nAttendance Summary:")
print(df["Average attendance on class"].describe())

attendance_col = "Average attendance on class"

# Find attendance values that are not numeric
attendance_numeric = pd.to_numeric(
    df[attendance_col], errors="coerce"
)

invalid_rows = df[attendance_numeric.isna()]

print("\nNon-numeric Attendance Records:")
print(invalid_rows[[attendance_col]])

print("\nNumber of non-numeric records:")
print(len(invalid_rows))

# Count attendance values below and above 75%
valid_attendance = attendance_numeric.dropna()

print("\nAttendance Eligibility Counts:")
print("Eligible (75 or above):", (valid_attendance >= 75).sum())
print("Not Eligible (below 75):", (valid_attendance < 75).sum())


