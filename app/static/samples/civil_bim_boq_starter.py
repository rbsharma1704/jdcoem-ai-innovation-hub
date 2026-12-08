import re, pandas as pd

with open("campus_block_sample.ifc") as f:
    vols = [float(x) for x in re.findall(r"Vol=([0-9.]+)m3", f.read())]
print(f"Total OpenBIM M25 concrete BOQ = {sum(vols):.4f} m3 (with 5% wastage = {sum(vols)*1.05:.4f} m3)")

beams = pd.read_csv("is456_beam_inputs.csv")
# Approx Mu_lim coefficient ~ 0.133 * fck * b * d^2 for Fe500 steel
beams["mu_lim_knm"] = round(0.133 * beams["fck_mpa"] * beams["b_mm"] * (beams["d_mm"] ** 2) / 1e6, 2)
beams["status"] = beams.apply(lambda r: "PASS" if r["mu_lim_knm"] >= r["mu_knm"] else "FAIL_OVER_REINFORCED", axis=1)
print(beams[["beam_id", "mu_knm", "mu_lim_knm", "status"]])
