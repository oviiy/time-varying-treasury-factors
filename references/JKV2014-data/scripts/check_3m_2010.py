import os
import numpy as np
import pandas as pd

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ext = pd.read_csv(os.path.join(root, "UnsmFB_GSW_70-2608.csv"))
fb = pd.read_csv(os.path.join(root, "UnsmFB_70-09.csv"))

print("FB 3m around the end of the original sample:")
sel = fb[(fb["date"] >= 20091101) & (fb["date"] <= 20100601)]
print(sel[["date", "3", "6", "12", "120"]].to_string(index=False))

print("\nExtended 3m around the splice (month-end rows):")
sel2 = ext[(ext["date"] >= 20091001) & (ext["date"] <= 20111201)]
print(sel2[["date", "3", "6", "12", "120"]].to_string(index=False))

print("\n2010 monthly values of the 3m column:")
print(ext[(ext["date"] >= 20100101) & (ext["date"] <= 20101231)][
    ["date", "3", "6", "9", "12"]
].to_string(index=False))
