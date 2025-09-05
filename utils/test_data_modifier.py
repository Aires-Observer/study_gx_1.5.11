import pandas as pd
import numpy as np
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(current_dir, "test_data_04.csv")

df = pd.read_csv(csv_path)
df.insert(0, "index", range(len(df)))
df.to_csv(csv_path, index=False, encoding="utf-8")