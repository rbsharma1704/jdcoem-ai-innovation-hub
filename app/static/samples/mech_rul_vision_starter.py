import pandas as pd
df = pd.read_csv("bearing_run_to_failure.csv")
# Split by bearing_id cleanly!
alerts = df[df["kurtosis"] > 5.0]
print("Early spall onset cycles:", alerts[["bearing_id", "cycle_idx", "rul_cycles"]])
