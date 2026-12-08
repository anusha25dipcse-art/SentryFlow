
import pandas as pd

df = pd.read_csv("student_training_data.csv")

print("\n1. DATASET SHAPE")
print(df.shape)

print("\n2. COLUMN INFORMATION")
print(df.info())

print("\n3. TARGET DISTRIBUTION")
print(df["attendance_eligibility"].value_counts())

print("\n4. TARGET PERCENTAGE")
print(df["attendance_eligibility"].value_counts(normalize=True) * 100)

print("\n5. MISSING VALUES")
print(df.isnull().sum())

print("\n6. DUPLICATE RECORDS")
print(df.duplicated().sum())

print("\n7. NUMERICAL FEATURES BY ELIGIBILITY")
print(df.groupby("attendance_eligibility").mean(numeric_only=True))

print("\n8. CATEGORICAL FEATURES")
for col in df.select_dtypes(include="object").columns:
    print("\n", col)
    print(pd.crosstab(df[col], df["attendance_eligibility"]))
    print("\nTARGET CORRELATION")

print(
    df.corr(numeric_only=True)["attendance_eligibility"]
    .sort_values(ascending=False)
)
