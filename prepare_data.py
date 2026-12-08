
import pandas as pd
import glob
import os

X = []
y = []

files = glob.glob("dataset/re1ob_*/metrics.parquet")

for file in files:

    df = pd.read_parquet(file)

    folder = os.path.basename(os.path.dirname(file))

    service = folder[len("re1ob_"):].rsplit("_", 2)[0]

    df = df.drop(columns=["time"], errors="ignore")

    features = df.mean()

    X.append(features)
    y.append(service)

X = pd.DataFrame(X)
X = X.fillna(0)

data = X.copy()
data["root_cause"] = y

data.to_csv("training_data.csv", index=False)

print("Training dataset created!")
print("Total samples:", len(data))
print("\nRoot cause distribution:")
print(data["root_cause"].value_counts())
