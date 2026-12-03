"""单声道 WAV 输入和输出接口。"""

import numpy as np

from .constants import FS


def load_wav(path: str, fs: int = FS) -> np.ndarray:
    """读取 WAV，转单声道并重采样到 fs，返回 [-1, 1] 内的一维 float64。"""
    raise NotImplementedError


def save_wav(path: str, x: np.ndarray, fs: int = FS) -> None:
    """归一化以避免削波，并保存为 16 bit 单声道 WAV。"""
    raise NotImplementedError
