"""由 C 实现的 BPSK 调制解调和帧处理接口。"""

import numpy as np

from .constants import FS, LENGTH_BITS, MAX_PAYLOAD_BYTES, SYNC_WORD


def text_to_bits(text: str) -> np.ndarray:
    """把 UTF-8 文本转换为 MSB-first、只含 0 和 1 的一维 int8 数组。"""
    data = np.frombuffer(text.encode("utf-8"), dtype=np.uint8)
    return np.unpackbits(data, bitorder="big").astype(np.int8)


def bits_to_text(bits: np.ndarray) -> str:
    """MSB-first 比特转文字；非法 UTF-8 字节用 ?，不完整尾字节用一个 ?。

    不替换本来合法的 U+FFFD 字符；非法比特值/维数仍抛出 ValueError。
    """
    bits = _as_bits(bits)
    complete = bits.size - bits.size % 8
    data = np.packbits(bits[:complete], bitorder="big").tobytes()
    parts = []
    offset = 0
    while offset < len(data):
        try:
            parts.append(data[offset:].decode("utf-8"))
            break
        except UnicodeDecodeError as error:
            parts.append(data[offset:offset + error.start].decode("utf-8"))
            parts.append("?" * (error.end - error.start))
            offset += error.end
    if complete != bits.size:
        parts.append("?")
    return "".join(parts)


def build_frame(payload_bits: np.ndarray) -> np.ndarray:
    """同步字 + 字节长度 + 数据 + CRC-8，MSB-first，不含前导 chirp。

    CRC 参数及覆盖范围见 _crc8；拒绝非整字节及超过255字节的数据。
    """
    payload_bits = _as_bits(payload_bits)
    if payload_bits.size % 8:
        raise ValueError("payload_bits must contain complete bytes")
    payload = np.packbits(payload_bits, bitorder="big").tobytes()
    if len(payload) > MAX_PAYLOAD_BYTES:
        raise ValueError(f"payload exceeds {MAX_PAYLOAD_BYTES} bytes")
    protected = len(payload).to_bytes(LENGTH_BITS // 8, "big") + payload
    body = np.frombuffer(protected + bytes([_crc8(protected)]), dtype=np.uint8)
    sync = np.fromiter((int(bit) for bit in SYNC_WORD), dtype=np.int8)
    return np.concatenate((sync, np.unpackbits(body, bitorder="big").astype(np.int8)))


def parse_frame(bits: np.ndarray) -> tuple[bool, np.ndarray]:
    """输入须恰好一帧并从同步字起；错误帧返回 (False, 空 int8 数组)。"""
    empty = np.empty(0, dtype=np.int8)
    try:
        bits = _as_bits(bits)
    except (TypeError, ValueError):
        return False, empty
    sync = np.fromiter((int(bit) for bit in SYNC_WORD), dtype=np.int8)
    overhead = sync.size + LENGTH_BITS + 8
    if bits.size < overhead or not np.array_equal(bits[:sync.size], sync):
        return False, empty
    length_bytes = np.packbits(bits[sync.size:sync.size + LENGTH_BITS], bitorder="big")
    length = int.from_bytes(length_bytes.tobytes(), "big")
    if length > MAX_PAYLOAD_BYTES or bits.size != overhead + 8 * length:
        return False, empty
    body = np.packbits(bits[sync.size:], bitorder="big").tobytes()
    if _crc8(body[:-1]) != body[-1]:
        return False, empty
    return True, bits[sync.size + LENGTH_BITS:-8].copy()


def _as_bits(bits: np.ndarray) -> np.ndarray:
    bits = np.asarray(bits)
    if bits.ndim != 1 or not np.all((bits == 0) | (bits == 1)):
        raise ValueError("bits must be a one-dimensional array of 0 and 1")
    return bits.astype(np.int8, copy=False)


def _crc8(data: bytes) -> int:
    """CRC-8: poly=0x07, init=0, refin/refout=False, xorout=0。

    输入为长度字节及数据字节（不含同步字），处理顺序为 MSB-first。
    """
    crc = 0
    for value in data:
        crc ^= value
        for _ in range(8):
            crc = ((crc << 1) ^ (0x07 if crc & 0x80 else 0)) & 0xFF
    return crc


def modulate(bits: np.ndarray, fc: float, baud: float, fs: int = FS) -> np.ndarray:
    """0 → -1、1 → +1，乘连续余弦载波，返回一维 float64。

    要求 fs/baud 为整数；空比特数组返回空波形。
    """
    samples_per_symbol = _samples_per_symbol(fc, baud, fs)
    bits = _as_bits(bits)
    symbols = 2.0 * bits.astype(np.float64) - 1.0
    baseband = np.repeat(symbols, samples_per_symbol)
    t = np.arange(baseband.size, dtype=np.float64) / fs
    return baseband * np.cos(2.0 * np.pi * fc * t)


def demodulate(sig: np.ndarray, fc: float, baud: float, fs: int = FS) -> np.ndarray:
    """同频同相相干解调，按符号积分判决，返回一维 int8。

    输入须对齐到第一个符号起点，且包含整数个完整符号。
    此函数不估计起点、载波相位或采样时钟偏差。
    """
    samples_per_symbol = _samples_per_symbol(fc, baud, fs)
    sig = np.asarray(sig, dtype=np.float64)
    if sig.ndim != 1 or not np.all(np.isfinite(sig)):
        raise ValueError("sig must be a finite one-dimensional array")
    if sig.size % samples_per_symbol:
        raise ValueError("sig must contain complete symbols aligned at sample 0")
    t = np.arange(sig.size, dtype=np.float64) / fs
    mixed = sig * np.cos(2.0 * np.pi * fc * t)
    scores = mixed.reshape(-1, samples_per_symbol).sum(axis=1)
    return (scores > 0.0).astype(np.int8)


def _samples_per_symbol(fc: float, baud: float, fs: int) -> int:
    """检查通信参数，禁止静默取整改变实际符号速率。"""
    if not all(np.isfinite(value) for value in (fc, baud, fs)):
        raise ValueError("fc, baud and fs must be finite")
    if fs <= 0 or baud <= 0 or not 0 < fc < fs / 2:
        raise ValueError("require fs > 0, baud > 0 and 0 < fc < fs/2")
    ratio = fs / baud
    count = round(ratio)
    if count < 1 or not np.isclose(ratio, count, rtol=0.0, atol=1e-9):
        raise ValueError("fs/baud must be a positive integer")
    return count
