"""由 D1 实现的滤波、复用和串扰度量接口。"""

import numpy as np

from .constants import FS


def bandpass(
    sig: np.ndarray, fc: float, bw: float, order: int = 4, fs: int = FS
) -> np.ndarray:
    """使用二阶节做零相位 Butterworth 滤波，通带为 fc ± bw/2。"""
    raise NotImplementedError


def fdm_mix(signals: list[np.ndarray]) -> np.ndarray:
    """各路补零到最长，再相加并归一化到峰值 0.9。"""
    raise NotImplementedError


def crosstalk_db(own: np.ndarray, leak: np.ndarray) -> float:
    """返回 10 * log10(泄漏功率 / 本路功率)。"""
    raise NotImplementedError
