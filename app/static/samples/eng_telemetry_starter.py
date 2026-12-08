import numpy as np, pandas as pd

df = pd.read_csv("motor_waveform.csv")
sig = df["accel_ms2"].to_numpy()
sig_zero_mean = sig - np.mean(sig)  # Always strip 9.81 m/s^2 gravity DC before FFT!
freqs = np.fft.rfftfreq(len(sig_zero_mean), d=1/200.0)
mags = np.abs(np.fft.rfft(sig_zero_mean))
print(f"Peak frequency = {freqs[np.argmax(mags)]:.1f} Hz")
