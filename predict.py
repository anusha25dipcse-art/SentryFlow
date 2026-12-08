
import pandas as pd
import glob
import joblib
import os

# Load trained model
model = joblib.load("model.pkl")

# Get an actual metrics file
files = glob.glob("dataset/re1ob_*/metrics.parquet")

file = files[0]

# Read metrics
df = pd.read_parquet(file)

# Extract features
df = df.drop(columns=["time"], errors="ignore")
features = df.mean()

# Arrange features in training order
sample = pd.DataFrame([features])
sample = sample.reindex(
    columns=model.feature_names_in_,
    fill_value=0
)

# Predict root cause
prediction = model.predict(sample)

print("Metrics File:", os.path.basename(os.path.dirname(file)))
print("Predicted Root Cause:", prediction[0])
