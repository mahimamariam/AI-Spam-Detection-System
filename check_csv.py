import pandas as pd

df = pd.read_csv("spam.csv", encoding="latin-1", header=None)

print(df.head(10))
print("\nColumns:", df.columns)
print("\nShape:", df.shape)