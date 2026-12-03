"""由 C 实现的 BPSK 调制解调和帧处理接口。"""

import numpy as np

from .constants import FS


def text_to_bits(text: str) -> np.ndarray:
    """把 UTF-8 文本转换为只含 0 和 1 的一维 int8 数组。"""
    raise NotImplementedError


def bits_to_text(bits: np.ndarray) -> str:
    """将比特解码为文本，解码失败的字节用 ? 代替。"""
    raise NotImplementedError


def build_frame(payload_bits: np.ndarray) -> np.ndarray:
    """添加同步字、长度和 CRC，返回比特数组，不含前导 chirp。"""
    raise NotImplementedError


def parse_frame(bits: np.ndarray) -> tuple[bool, np.ndarray]:
    """检查同步字和 CRC，返回校验结果和数据比特。"""
    raise NotImplementedError


def modulate(bits: np.ndarray, fc: float, baud: float, fs: int = FS) -> np.ndarray:
    """将比特映射为 ±1 后乘余弦载波，返回峰值不超过 1 的一维 float64。"""
    raise NotImplementedError


def demodulate(sig: np.ndarray, fc: float, baud: float, fs: int = FS) -> np.ndarray:
    """相干解调并返回 0/1 比特数组，输入须对齐到第一个符号起点。"""
    raise NotImplementedError
