import json
specs = json.load(open("bracket_specs.json"))
assert specs["thickness_mm"] >= specs["min_wall_thickness_mm"], "Thin wall print hazard!"
est_vol_cm3 = (specs["arm_length_mm"] * specs["width_mm"] * specs["thickness_mm"]) / 1000.0
print(f"Nominal arm volume: {est_vol_cm3:.2f} cm3")
