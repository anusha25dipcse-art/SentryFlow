
import pickle
import numpy as np
from pathlib import Path

model_path = Path(__file__).with_name("student_eligibility_ml_model.pkl")

with open(model_path, "rb") as file:
    model = pickle.load(file)

print("Eligibility model loaded successfully!")

attendance_values = [60, 70, 74, 75, 80, 95]

print("\nELIGIBILITY PREDICTIONS")
print("----------------------")

for attendance in attendance_values:
    student_data = np.array([[attendance]])
    prediction = model.predict(student_data)[0]

    result = "Eligible" if prediction == 1 else "Not Eligible"

    print(f"{attendance}% attendance -> {result}")
