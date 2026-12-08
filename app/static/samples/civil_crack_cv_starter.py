import pandas as pd
df = pd.read_csv("wall_crack_metrics.csv")
df["width_mm"] = df["pixel_width"] / df["px_per_mm"]
df["urgent_shear"] = (df["width_mm"] >= 0.8) & (df["angle_deg"].between(35, 55))
print(df[["crack_id", "width_mm", "urgent_shear"]])
