import numpy as np
from scipy.signal import fftconvolve

from common.channel import chirp
from common.constants import FS

print("========== DECONVOLUTION TIMING TEST ==========")

# Generate reference sweep
ref = chirp(100, 16000, 8.0, FS)

# Known direct arrival at exactly 3 seconds
delay = 3 * FS

# Simulate a perfect recording
rec = np.zeros(delay + len(ref) + 3 * FS)
rec[delay:delay + len(ref)] = ref

# Same deconvolution procedure as estimate_ir
from scipy.fft import next_fast_len

nfft = next_fast_len(len(rec) + len(ref) - 1)

R = np.fft.rfft(rec, n=nfft)
X = np.fft.rfft(ref, n=nfft)

power = np.abs(X) ** 2
eps = 1e-3 * np.max(power)

H = R * np.conj(X) / (power + eps)
ir = np.fft.irfft(H, n=nfft)

peak = int(np.argmax(np.abs(ir)))

print("Expected arrival:", delay / FS, "s")
print("Detected arrival:", peak / FS, "s")
print("Timing error:", (peak - delay) / FS * 1000, "ms")
print("Peak amplitude:", np.max(np.abs(ir)))

print("\nTEST COMPLETED.")
