"""由 D2 实现的信道仿真和误码率评估接口。"""

import logging

import numpy as np
from scipy.fft import irfft, next_fast_len, rfft
from scipy.signal import fftconvolve


logger = logging.getLogger(__name__)


def _as_waveform(values: np.ndarray, name: str) -> np.ndarray:
    values = np.asarray(values)
    if values.ndim != 1 or np.iscomplexobj(values):
        raise ValueError(f"{name} 必须是一维实数数组")
    waveform = values.astype(np.float64, copy=False)
    if not np.all(np.isfinite(waveform)):
        raise ValueError(f"{name} 只能包含有限值")
    return waveform


def apply_channel(sig: np.ndarray, ir: np.ndarray) -> np.ndarray:
    """用 fftconvolve 模拟信道，输出截断到与 sig 等长。"""
    sig = _as_waveform(sig, "sig")
    ir = _as_waveform(ir, "ir")
    if not ir.size:
        raise ValueError("冲激响应不能为空")
    if not sig.size:
        return sig.copy()
    return fftconvolve(sig, ir, mode="full")[:sig.size]


def add_noise(
    sig: np.ndarray, snr_db: float, rng: np.random.Generator | None = None
) -> np.ndarray:
    """按波形的均方功率加入实高斯白噪声，信噪比以 dB 表示。"""
    sig = _as_waveform(sig, "sig")
    snr_db = float(snr_db)
    if np.isnan(snr_db) or np.isneginf(snr_db):
        raise ValueError("snr_db 必须是有限值或正无穷")
    peak = np.max(np.abs(sig), initial=0.0)
    if peak == 0.0 or np.isposinf(snr_db):
        return sig.copy()

    rms = peak * np.sqrt(np.mean((sig / peak) ** 2))
    noise_std = rms * 10.0 ** (-snr_db / 20.0)
    if rng is None:
        rng = np.random.default_rng()
    return sig + rng.normal(0.0, noise_std, size=sig.size)


def ber(tx_bits: np.ndarray, rx_bits: np.ndarray) -> float:
    """计算误码率，长度不同时按较短者比较并记录警告。"""
    tx_bits = np.asarray(tx_bits)
    rx_bits = np.asarray(rx_bits)
    for bits in (tx_bits, rx_bits):
        if bits.ndim != 1 or not np.all((bits == 0) | (bits == 1)):
            raise ValueError("比特必须是只含 0 和 1 的一维数组")

    count = min(tx_bits.size, rx_bits.size)
    if count == 0:
        raise ValueError("没有可比较的比特")
    if tx_bits.size != rx_bits.size:
        logger.warning(
            "发送 %d 位、接收 %d 位，按前 %d 位计算误码率",
            tx_bits.size, rx_bits.size, count,
        )
    return np.count_nonzero(tx_bits[:count] != rx_bits[:count]) / count


def equalize(rx: np.ndarray, ir: np.ndarray, eps: float = 1e-2) -> np.ndarray:
    """离线正则化逆滤波，从索引 0 截取与 rx 等长的实信号。"""
    rx = _as_waveform(rx, "rx")
    ir = _as_waveform(ir, "ir")
    eps = float(eps)
    if not ir.size:
        raise ValueError("冲激响应不能为空")
    if not np.isfinite(eps) or eps <= 0:
        raise ValueError("eps 必须是有限正数")
    if not rx.size:
        return rx.copy()

    fft_length = next_fast_len(rx.size + ir.size - 1, real=True)
    response = rfft(ir, n=fft_length)
    inverse = np.conj(response) / (np.abs(response) ** 2 + eps)
    restored = irfft(rfft(rx, n=fft_length) * inverse, n=fft_length)[:rx.size]
    if not np.all(np.isfinite(restored)):
        raise ValueError("均衡结果包含非有限值")
    return restored
