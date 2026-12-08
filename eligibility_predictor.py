
import pickle
from pathlib import Path
import numpy as np

MODEL_PATH = Path(__file__).with_name(
    "student_eligibility_ml_model.pkl"
)

with open(MODEL_PATH, "rb") as file:
    model = pickle.load(file)


def predict_eligibility(attendance):
    try:
        attendance = float(attendance)
    except (TypeError, ValueError):
        raise ValueError("Attendance must be a number.")

    if not np.isfinite(attendance) or not 0 <= attendance <= 100:
        raise ValueError("Attendance must be between 0 and 100.")

    prediction = int(model.predict([[attendance]])[0])

    return {
        "attendance": attendance,
        "prediction": prediction,
        "eligibility": (
            "Eligible" if prediction == 1 else "Not Eligible"
        )
    }
