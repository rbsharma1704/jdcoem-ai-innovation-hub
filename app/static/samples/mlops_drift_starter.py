import pandas as pd

def check_mean_shift(csv_path: str = "reference_vs_current_scores.csv") -> float:
    df = pd.read_csv(csv_path)
    ref_mean = df[df["split"] == "reference"]["attendance_wk4"].mean()
    cur_mean = df[df["split"] == "current"]["attendance_wk4"].mean()
    drift = round(abs(ref_mean - cur_mean), 2)
    print(f"Attendance covariate shift = {drift}%")
    return drift

if __name__ == "__main__":
    check_mean_shift()
