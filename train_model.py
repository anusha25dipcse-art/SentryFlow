
import pandas as pd
import pickle

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix
)

from imblearn.over_sampling import SMOTE

# 1. Load the original prepared dataset
df = pd.read_csv("student_training_data.csv")

# 2. Use average attendance as the only input
X = df[["Average attendance on class"]]
y = df["attendance_eligibility"]

print("Original Dataset:", len(df))

print("\nOriginal Class Distribution:")
print(y.value_counts())

# 3. Verify eligibility labels
expected_labels = (
    X["Average attendance on class"] >= 75
).astype(int)

if not (y.reset_index(drop=True) == expected_labels.reset_index(drop=True)).all():
    raise ValueError("Dataset labels do not match the 75% eligibility threshold.")

# 4. Split original data into training and testing
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining Records Before Balancing:")
print(y_train.value_counts())

print("\nTesting Records:")
print(y_test.value_counts())

# 5. Apply SMOTE only to training data
smote = SMOTE(
    sampling_strategy="auto",
    random_state=42,
    k_neighbors=5
)

X_train_balanced, y_train_balanced = smote.fit_resample(
    X_train,
    y_train
)

print("\nTraining Records After Synthetic Data Generation:")
print(y_train_balanced.value_counts())

print("\nBalanced Training Dataset Size:",
      len(X_train_balanced))

# 6. Create Random Forest classifier
model = RandomForestClassifier(
    n_estimators=300,
    random_state=42,
    min_samples_leaf=2
)

# 7. Train the ML model
model.fit(X_train_balanced, y_train_balanced)

print("\nRandom Forest Model Training Completed!")

# 8. Predict eligibility using the trained model
y_pred = model.predict(X_test)

# 9. Evaluate the trained model
print("\n========== FINAL TEST RESULTS ==========")

print("Accuracy:",
      round(accuracy_score(y_test, y_pred) * 100, 2), "%")

print("Balanced Accuracy:",
      round(balanced_accuracy_score(y_test, y_pred) * 100, 2), "%")

print("\nClassification Report:")

print(classification_report(
    y_test,
    y_pred,
    labels=[0, 1],
    target_names=["Not Eligible", "Eligible"],
    zero_division=0
))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred, labels=[0, 1]))

# 10. Save the actual trained ML model
with open("student_eligibility_ml_model.pkl", "wb") as file:
    pickle.dump(model, file)

print("\nTrained ML Model Saved Successfully!")
print("File: student_eligibility_ml_model.pkl")

# 11. Demonstrate predictions using the trained model
print("\n========== SAMPLE ML PREDICTIONS ==========")

sample_data = pd.DataFrame({
    "Average attendance on class": [60, 70, 74, 75, 80, 95]
})

sample_predictions = model.predict(sample_data)

for attendance, prediction in zip(
    sample_data["Average attendance on class"],
    sample_predictions
):
    result = "Eligible" if prediction == 1 else "Not Eligible"
    print(f"Attendance: {attendance}% -> {result}")
