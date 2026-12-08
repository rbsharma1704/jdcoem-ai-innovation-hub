import numpy as np, pandas as pd
df = pd.read_csv("current_harmonics_50hz.csv")
fft = np.abs(np.fft.rfft(df["current_a"]))
freqs = np.fft.rfftfreq(len(df), d=1/1600.0)
i50 = np.argmin(np.abs(freqs - 50))
i150 = np.argmin(np.abs(freqs - 150))
i250 = np.argmin(np.abs(freqs - 250))
thd = 100.0 * np.sqrt(fft[i150]**2 + fft[i250]**2) / fft[i50]
print(f"Current THD = {thd:.2f}% (IEEE-519 alert if > 8%)")
