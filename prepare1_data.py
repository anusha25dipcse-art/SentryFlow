
import pandas as pd

# Read the Excel dataset
df = pd.read_excel("Students_Performance_data_set.xlsx")

# Convert attendance into numeric values
df["Average attendance on class"] = pd.to_numeric(
    df["Average attendance on class"],
    errors="coerce"
)

# Remove rows with invalid attendance
df = df.dropna(subset=["Average attendance on class"])

# Create attendance eligibility column
df["attendance_eligibility"] = (
    df["Average attendance on class"] >= 75
).astype(int)



# Identify numerical columns
numeric_columns = df.select_dtypes(
    include=["number"]
).columns

# Identify text columns
text_columns = df.select_dtypes(
    exclude=["number"]
).columns

# Fill missing values in numerical columns
for column in numeric_columns:
    if df[column].isnull().sum() > 0:
        median_value = df[column].median()
        df[column] = df[column].fillna(median_value)

# Fill missing values in text columns
for column in text_columns:
    df[column] = df[column].fillna("Unknown")

# Save the prepared dataset
df.to_csv("student_training_data.csv", index=False)

# Display results
print("Student dataset prepared successfully!")

print("\nTotal samples:", len(df))

# Display eligibility distribution
print("\nAttendance Eligibility Distribution:")
print(
    df["attendance_eligibility"]
    .value_counts()
    .rename(index={1: "Eligible", 0: "Not Eligible"})
)

# Display missing values
print("\nMissing Values:")
print(df.isnull().sum())

# Display class percentages
print("\nClass Percentages:")
print(
    df["attendance_eligibility"]
    .value_counts(normalize=True) * 100
)

print("\nDataset preparation completed!")
