import pandas as pd
df = pd.read_csv("li_ion_drive_cycle.csv")
# Split by cycle_id — never randomly split adjacent seconds across train/test!
train = df[df["cycle_id"] == "CYC_A"]
test = df[df["cycle_id"] == "CYC_B"]
print("Train cycles:", train["cycle_id"].unique().tolist(), "| Test cycles:", test["cycle_id"].unique().tolist())
