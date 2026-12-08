
import pickle
import pandas as pd

# Load Member 2's trained model
model_path = "student_eligibility_ml_model.pkl"

with open(model_path, "rb") as file:
    model = pickle.load(file)

print("Eligibility model loaded successfully!")

# Test different attendance percentages
attendance_values = [60, 70, 74, 75, 80, 95]

print("\nSTUDENT ELIGIBILITY PREDICTIONS")
print("--------------------------------")

for attendance in attendance_values:

    student_data = pd.DataFrame({
        "Average attendance on class": [attendance]
    })

    prediction = model.predict(student_data)[0]

    result = "Eligible" if prediction == 1 else "Not Eligible"

    print(f"Attendance: {attendance}% -> {result}")
