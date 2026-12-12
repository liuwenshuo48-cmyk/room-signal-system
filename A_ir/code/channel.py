"""Signal generation and room impulse response estimation."""

import numpy as np
from scipy.signal import chirp as scipy_chirp
from scipy.fft import next_fast_len

from .constants import FS


def chirp(f0: float, f1: float, T: float, fs: int = FS) -> np.ndarray:
    """Generate a logarithmic sweep with peak amplitude 0.9."""

    if f0 <= 0 or f1 <= f0:
        raise ValueError("Require 0 < f0 < f1.")

    if T <= 0 or fs <= 0:
        raise ValueError("Duration and sampling rate must be positive.")

    if f1 >= fs / 2:
        raise ValueError("f1 must be below Nyquist frequency.")

    t = np.arange(round(T * fs), dtype=np.float64) / fs

    signal = scipy_chirp(
        t,
        f0=f0,
        t1=T,
        f1=f1,
        method="logarithmic"
    )

    signal = np.asarray(signal, dtype=np.float64)
    signal *= 0.9 / np.max(np.abs(signal))

    return signal


def estimate_ir(
    rec: np.ndarray,
    ref: np.ndarray,
    fs: int = FS,
    eps_ratio: float = 1e-3
) -> np.ndarray:
    """
    Estimate room impulse response using regularized frequency-domain
    deconvolution.

    The output retains approximately 5 ms before the strongest impulse
    response peak and is normalized to maximum absolute amplitude 1.
    """

    rec = np.asarray(rec, dtype=np.float64).squeeze()
    ref = np.asarray(ref, dtype=np.float64).squeeze()

    if rec.ndim != 1 or ref.ndim != 1:
        raise ValueError("rec and ref must be one-dimensional signals.")

    if len(rec) == 0 or len(ref) == 0:
        raise ValueError("rec and ref cannot be empty.")

    if not np.all(np.isfinite(rec)) or not np.all(np.isfinite(ref)):
        raise ValueError("Signals must contain only finite values.")

    if fs <= 0:
        raise ValueError("Sampling rate must be positive.")

    if not 0 < eps_ratio:
        raise ValueError("eps_ratio must be positive.")

    if np.max(np.abs(ref)) == 0:
        raise ValueError("Reference signal cannot be zero.")

    if np.max(np.abs(rec)) == 0:
        raise ValueError("Recording signal cannot be zero.")

    # FFT length sufficient for linear convolution
    nfft = next_fast_len(len(rec) + len(ref) - 1)

    R = np.fft.rfft(rec, n=nfft)
    X = np.fft.rfft(ref, n=nfft)

    power = np.abs(X) ** 2
    eps = eps_ratio * np.max(power)

    # Regularized frequency-domain deconvolution
    H = R * np.conj(X) / (power + eps)

    # Convert estimated frequency response to time domain
    ir = np.fft.irfft(H, n=nfft)
    ir = np.asarray(ir, dtype=np.float64)

    # Locate the strongest direct-arrival candidate
    peak_index = int(np.argmax(np.abs(ir)))

    # Retain approximately 5 ms before the peak
    pre_samples = round(0.005 * fs)
    start = max(0, peak_index - pre_samples)

    # Retain the estimated response within the recording duration
    ir = ir[start:min(nfft, len(rec) + start)]

    # Normalize
    peak = np.max(np.abs(ir))

    if peak > 0:
        ir = ir / peak

    return np.asarray(ir, dtype=np.float64)
