import pandas as pd
df = pd.read_csv("cnc_machine_oee_log.csv")
df["avail"] = (df["planned_min"] - df["downtime_min"]) / df["planned_min"]
df["perf"] = (df["ideal_cycle_min"] * df["total_parts"]) / (df["planned_min"] - df["downtime_min"])
df["qual"] = df["good_parts"] / df["total_parts"]
df["oee_pct"] = round(df["avail"] * df["perf"] * df["qual"] * 100, 1)
print(df[["shift_id", "oee_pct"]])
