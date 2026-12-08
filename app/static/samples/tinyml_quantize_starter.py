"""TensorFlow Lite INT8 post-training quantization starter (SWE-IOT-601)."""
import numpy as np


def representative_data_gen():
    # Feeds realistic sensor ranges (not zeroes!) so INT8 scale & zero-point calibrate cleanly
    rng = np.random.default_rng(42)
    for _ in range(50):
        sample = rng.normal(loc=[0.0, 0.0, 9.8], scale=[0.5, 0.5, 0.8], size=(1, 3)).astype(np.float32)
        yield [sample]


if __name__ == "__main__":
    first = next(representative_data_gen())[0]
    print("Representative calibration tensor shape:", first.shape, first.dtype)
