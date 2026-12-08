import json
lc = json.load(open("bracket_load_cases.json"))
moment_nmm = lc["force_N"] * lc["lever_arm_mm"]
# Bending stress sigma = M*c/I = 6M / (b*h^2)
sigma_mpa = (6.0 * moment_nmm) / (lc["section_b_mm"] * (lc["section_h_mm"] ** 2))
sf = lc["yield_strength_mpa"] / sigma_mpa
print(f"Peak bending stress = {sigma_mpa:.1f} MPa | Safety Factor = {sf:.2f}")
