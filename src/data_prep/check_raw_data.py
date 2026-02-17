import pandas as pd
import os

data_dir = 'data'
files = ['vitalPeriodic.csv', 'lab.csv']

for f in files:
    path = os.path.join(data_dir, f)
    if os.path.exists(path):
        print(f"\n--- {f} ---")
        df = pd.read_csv(path, nrows=5)
        print(df.columns.tolist())
        print(df.head())
    else:
        print(f"\n❌ {f} NOT FOUND")
