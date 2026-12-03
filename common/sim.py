"""由 D2 实现的信道仿真和误码率评估接口。"""

import numpy as np


def apply_channel(sig: np.ndarray, ir: np.ndarray) -> np.ndarray:
    """用 fftconvolve 模拟信道，输出截断到与 sig 等长。"""
    raise NotImplementedError


def add_noise(
    sig: np.ndarray, snr_db: float, rng: np.random.Generator | None = None
) -> np.ndarray:
    """加入指定信噪比的白噪声，使用传入的随机数生成器复现实验。"""
    raise NotImplementedError


def ber(tx_bits: np.ndarray, rx_bits: np.ndarray) -> float:
    """计算误码率，长度不同时按较短者比较并记录警告。"""
    raise NotImplementedError


def equalize(rx: np.ndarray, ir: np.ndarray, eps: float = 1e-2) -> np.ndarray:
    """在频域应用 conj(H) / (|H|² + eps)，返回时域信号。"""
    raise NotImplementedError
