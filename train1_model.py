
import pandas as pd
import pickle

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    balanced_accuracy_score,
    f1_score
)

from imblearn.over_sampling import RandomOverSampler

# Step 1: Load the prepared dataset
df = pd.read_csv("student_training_data.csv")

# Step 2: Separate input features and target
X = df.drop("attendance_eligibility", axis=1)
y = df["attendance_eligibility"]

# Step 3: Split data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Step 4: Convert categorical columns into numerical columns
X_train = pd.get_dummies(X_train)
X_test = pd.get_dummies(X_test)

# Make training and testing columns the same
X_test = X_test.reindex(
    columns=X_train.columns,
    fill_value=0
)

# Replace missing values
X_train = X_train.fillna(0)
X_test = X_test.fillna(0)

# Step 5: Display class distribution before balancing
print("Before Balancing:")
print(y_train.value_counts())

# Step 6: Apply Random Oversampling
ros = RandomOverSampler(random_state=42)

X_train_balanced, y_train_balanced = ros.fit_resample(
    X_train,
    y_train
)

print("\nAfter Balancing:")
print(y_train_balanced.value_counts())

# Step 7: Create Random Forest model
model = RandomForestClassifier(
    n_estimators=300,
    max_depth=15,
    min_samples_split=5,
    min_samples_leaf=2,
    random_state=42
)

# Step 8: Train the model
model.fit(X_train_balanced, y_train_balanced)

print("\nModel Training Completed!")

# Step 9: Get prediction probabilities
y_prob = model.predict_proba(X_test)

# Step 10: Test different thresholds
thresholds = [0.50, 0.45, 0.40, 0.35, 0.30]

print("\n========== THRESHOLD COMPARISON ==========")

for threshold in thresholds:

    y_threshold_pred = []

    for prob in y_prob:

        if prob[0] >= threshold:
            y_threshold_pred.append(0)
        else:
            y_threshold_pred.append(1)

    print("\nThreshold:", threshold)

    print("Accuracy:",
          accuracy_score(y_test, y_threshold_pred) * 100, "%")

    print("Balanced Accuracy:",
          balanced_accuracy_score(y_test, y_threshold_pred) * 100, "%")

    print("Macro F1-score:",
          f1_score(y_test, y_threshold_pred, average="macro"))

    print("\nClassification Report:")

    print(classification_report(
        y_test,
        y_threshold_pred,
        labels=[0, 1],
        target_names=["Not Eligible", "Eligible"],
        zero_division=0
    ))

    print("Confusion Matrix:")
    print(confusion_matrix(y_test, y_threshold_pred))

# Step 11: Use default threshold for final baseline evaluation
y_pred = model.predict(X_test)

print("\n========== DEFAULT MODEL RESULTS ==========")

print("Accuracy:", accuracy_score(y_test, y_pred) * 100, "%")

print("\nClassification Report:")
print(classification_report(
    y_test,
    y_pred,
    labels=[0, 1],
    target_names=["Not Eligible", "Eligible"],
    zero_division=0
))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# Step 12: Save model and feature columns
with open("student_model.pkl", "wb") as file:

    pickle.dump(
        (model, X_train.columns.tolist()),
        file
    )

print("\nModel saved successfully!")
