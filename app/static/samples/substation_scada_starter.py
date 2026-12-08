import pandas as pd
df = pd.read_csv("substation_telemetry_sample.csv")
trips = df[(df["voltage_kv"] < 9.9) | (df["breaker_state"] == "TRIPPED")]
print("Substation Alarms:", trips.to_dict(orient="records"))
