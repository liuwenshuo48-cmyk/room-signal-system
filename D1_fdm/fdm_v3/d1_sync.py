"""C的单帧前导检测/固定相位校正；公共modem接口保持不变。

接收器不需要已知发送延迟或相位。当前不处理持续频偏、时钟漂移或多帧。
"""

import numpy as np
from scipy.signal import correlate, windows

from common.constants import (BAUD, FC1, FRAME_SILENCE, FS, LENGTH_BITS,
                              PREAMBLE_DURATION, SYNC_WORD)
from common.modem import bits_to_text, build_frame, modulate, parse_frame, text_to_bits


# C新增的本地前导/检测约定；尚未写入M维护的公共常量和README。
PREAMBLE_HALF_BANDWIDTH_HZ = 1000.0
PREAMBLE_TUKEY_ALPHA = 0.1
DETECTION_THRESHOLD = 0.35


def preamble_template(fc: float = FC1, fs: int = FS) -> np.ndarray:
    """复线性chirp模板，发送时取实部，复相关模值用于相位鲁棒检测。"""
    low = fc - PREAMBLE_HALF_BANDWIDTH_HZ
    high = fc + PREAMBLE_HALF_BANDWIDTH_HZ
    if not 0 < low < high < fs / 2:
        raise ValueError("preamble band must lie inside (0, fs/2)")
    t = np.arange(round(PREAMBLE_DURATION * fs)) / fs
    phase = 2 * np.pi * (low * t + (high - low) * t ** 2 / (2 * PREAMBLE_DURATION))
    return windows.tukey(t.size, PREAMBLE_TUKEY_ALPHA) * np.exp(1j * phase)


def make_packet(text: str, fc: float = FC1, baud: float = BAUD,
                fs: int = FS) -> np.ndarray:
    """完整单帧音频（chirp+静音+BPSK），一维float64，峰值不超过1。"""
    frame = build_frame(text_to_bits(text))
    body = modulate(frame, fc, baud, fs)
    return np.concatenate((preamble_template(fc, fs).real,
                           np.zeros(round(FRAME_SILENCE * fs)), body))


def receive_packet(recording: np.ndarray, fc: float = FC1, baud: float = BAUD,
                   fs: int = FS, *, diagnostics: bool = False) -> dict:
    """从含前后空白的录音找一帧；失败返回ok=False及原因，不返回坏帧文字。

    仅固定相位校正。取最强前导候选，不对整段录音进行多帧搜索。
    phase_deg是相对于估计数据起点的相位，包含定位偏差的载波相移。
    diagnostics=True时附硬判决比特供事后BER统计；坏帧仍不返回文字。
    """
    # 复用公共参数检查，不引入新的符号速率取整行为。
    modulate(np.empty(0, dtype=np.int8), fc, baud, fs)
    template = preamble_template(fc, fs)
    recording = np.asarray(recording, dtype=np.float64)
    if recording.ndim != 1 or not np.isfinite(recording).all():
        raise ValueError("recording must be a finite one-dimensional array")
    result = dict(ok=False, text="", reason="", preamble_start_sample=None,
                  frame_start_sample=None, phase_deg=None, detection_score=0.0)

    def fail(reason):
        result["reason"] = reason
        return result

    if recording.size < template.size:
        return fail("recording shorter than preamble")
    peak = float(np.max(np.abs(recording)))
    if peak == 0:
        return fail("no signal")
    # 按整段峰值缩放以避免能量累加时的数值溢出，不改变相关分数。
    signal = recording / peak
    correlation = correlate(signal, template, mode="valid", method="fft")
    cumulative = np.concatenate(([0.0], np.cumsum(signal ** 2)))
    energy = np.maximum(cumulative[template.size:] - cumulative[:-template.size], 0)
    denominator = np.sqrt(energy * np.sum(np.abs(template) ** 2))
    scores = np.zeros_like(energy)
    # D1 local adaptation: exclude quiet windows affected by cumulative-sum
    # cancellation and FFT roundoff. Relative window-energy floor: -80 dB.
    valid = energy > max(float(energy.max()) * 1e-8, np.finfo(float).eps)
    scores[valid] = np.sqrt(2) * np.abs(correlation[valid]) / denominator[valid]
    start = int(np.argmax(scores))
    result["detection_score"] = float(scores[start])
    if scores[start] < DETECTION_THRESHOLD:
        return fail("no reliable preamble")
    frame_start = start + template.size + round(FRAME_SILENCE * fs)
    result.update(preamble_start_sample=start, frame_start_sample=frame_start)
    samples_per_symbol = round(fs / baud)
    available_symbols = (signal.size - frame_start) // samples_per_symbol
    sync = np.array([int(bit) for bit in SYNC_WORD], dtype=np.int8)
    if available_symbols < sync.size + LENGTH_BITS:
        return fail("incomplete header")

    # 每个符号对复本振积分，同时保留I/Q分量；已知同步字符号用于估相位。
    data = signal[frame_start:frame_start + available_symbols * samples_per_symbol]
    time = np.arange(data.size) / fs
    symbols = (data * np.exp(-2j * np.pi * fc * time)).reshape(
        -1, samples_per_symbol).sum(axis=1)
    phase = float(np.angle(np.sum(symbols[:sync.size] * (2 * sync - 1))))
    result["phase_deg"] = float(np.rad2deg(phase))
    bits = (np.real(symbols * np.exp(-1j * phase)) > 0).astype(np.int8)
    if diagnostics:
        result["diagnostics"] = dict(hard_bits=bits.tolist(),
                                     sync_word_ok=bool(np.array_equal(bits[:sync.size], sync)))
    if not np.array_equal(bits[:sync.size], sync):
        return fail("sync word mismatch")
    length = int.from_bytes(np.packbits(bits[sync.size:sync.size + LENGTH_BITS],
                                       bitorder="big").tobytes(), "big")
    total_bits = sync.size + LENGTH_BITS + length * 8 + 8
    if available_symbols < total_bits:
        return fail("incomplete frame")
    ok, payload = parse_frame(bits[:total_bits])
    if not ok:
        return fail("frame CRC failed")
    result.update(ok=True, text=bits_to_text(payload), reason="CRC passed",
                  frame_bits=total_bits, payload_bytes=length)
    return result
