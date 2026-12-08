"""D1 bandpass filtering, frequency division multiplexing and leakage power."""
import numpy as np
from scipy.signal import butter, sosfiltfilt

from .constants import FS


def _wave(signal):
    signal = np.asarray(signal, dtype=float)
    if signal.ndim != 1 or not np.all(np.isfinite(signal)):
        raise ValueError("Expected a finite one-dimensional waveform")
    return signal


def bandpass(sig: np.ndarray, fc: float, bw: float, order: int = 4,
             fs: int = FS) -> np.ndarray:
    """Zero-phase Butterworth bandpass, fc ± bw/2; order is total bandpass order."""
    sig = _wave(sig)
    if not isinstance(order, (int, np.integer)) or order < 2 or order % 2:
        raise ValueError("Total bandpass order must be a positive even integer")
    sos = butter(order // 2, [fc - bw / 2, fc + bw / 2], fs=fs,
                 btype="bandpass", output="sos")
    return sosfiltfilt(sos, sig)


def fdm_mix(signals: list[np.ndarray]) -> np.ndarray:
    """Zero-pad each channel at the end and normalize the mixture to peak 0.9."""
    waves = [_wave(signal) for signal in signals]
    mix = np.zeros(max((wave.size for wave in waves), default=0))
    for wave in waves:
        mix[:wave.size] += wave
    peak = np.max(np.abs(mix), initial=0.0)
    return (mix / peak) * 0.9 if peak else mix


def crosstalk_db(own: np.ndarray, leak: np.ndarray) -> float:
    """Leak-to-desired power ratio over the same observation window, in dB."""
    own, leak = _wave(own), _wave(leak)
    if own.size == 0 or own.shape != leak.shape:
        raise ValueError("Expected equal nonempty observation windows")
    if not np.any(own):
        raise ValueError("Desired signal power is zero")
    if not np.any(leak):
        return -np.inf
    return float(20 * np.log10(np.linalg.norm(leak) / np.linalg.norm(own)))
