import pandas as pd
mixes = pd.read_csv("concrete_mix_trials.csv")
best = mixes[mixes["strength_28d_mpa"] >= 35.0].sort_values("co2_kg_per_m3").iloc[0]
print("Best low-CO2 M30+ mix:", best.to_dict())
