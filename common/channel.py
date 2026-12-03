"""由 A 实现的参考扫频和冲激响应估计接口。"""

import numpy as np

from .constants import FS


def chirp(f0: float, f1: float, T: float, fs: int = FS) -> np.ndarray:
    """生成 T 秒的对数扫频，返回一维 float64，峰值幅度为 0.9。"""
    raise NotImplementedError


def estimate_ir(
    rec: np.ndarray, ref: np.ndarray, fs: int = FS, eps_ratio: float = 1e-3
) -> np.ndarray:
    """正则化去卷积，eps = eps_ratio * max(|X|²)。

    返回一维 float64，保留直达声前约 5 ms，最大绝对值归一化为 1。
    """
    raise NotImplementedError
