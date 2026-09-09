import pandas as pd

p = r"C:\Users\junhu\Documents\research\yield_curve\JKV2014-data\feds200628.csv"
df = pd.read_csv(p)
print(df.shape)
print(df.columns[:60].tolist())
print(df.iloc[-1, :8])
print(df.iloc[0, :8])
