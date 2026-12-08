
import glob
import pandas as pd

files = glob.glob("dataset/re1ob_*/metrics.parquet")

print("Number of metric files:", len(files))

if files:
    df = pd.read_parquet(files[0])

    print("\nFirst few rows:")
    print(df.head())

    print("\nColumn names:")
    print(df.columns.tolist())
else:
    print("No metric files found!")
