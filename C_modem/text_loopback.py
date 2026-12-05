r"""用途：文字→组帧→BPSK→PCM16 WAV→解调→验帧→文字的离线演示。

输入：--text 指定UTF-8文字，最长255字节；默认中英混合文本。
输出：materials/C/02_text_loopback/ 中的WAV、恢复文字和结果JSON。
运行：仓库根目录 .venv\Scripts\python.exe -m C_modem.text_loopback
注意：WAV仅含BPSK帧，无前导chirp；不代表手机/空气传输成功。
"""

import argparse
import json
from pathlib import Path

import numpy as np
import soundfile as sf

from common.constants import BAUD, FC1, FS, LENGTH_BITS, MAX_PAYLOAD_BYTES, SYNC_WORD
from common.modem import (bits_to_text, build_frame, demodulate, modulate,
                          parse_frame, text_to_bits)


OUTPUT = Path(__file__).resolve().parents[1] / "materials" / "C" / "02_text_loopback"


def main():
    parser = argparse.ArgumentParser(description="Offline BPSK text/WAV loopback (no acoustic test)")
    parser.add_argument("--text", default="你好，房间！Hello, room!", help="At most 255 UTF-8 bytes")
    args = parser.parse_args()
    if len(args.text.encode("utf-8")) > MAX_PAYLOAD_BYTES:
        parser.error("Text exceeds 255 UTF-8 bytes")

    payload = text_to_bits(args.text)
    frame = build_frame(payload)
    signal = modulate(frame, FC1, BAUD, FS)
    float_bits = demodulate(signal, FC1, BAUD, FS)
    float_ok, float_payload = parse_frame(float_bits)
    assert float_ok and bits_to_text(float_payload) == args.text

    OUTPUT.mkdir(parents=True, exist_ok=True)
    wav = OUTPUT / "demo_frame_only.wav"
    # 公共audio_io仍为占位；此处直接用soundfile保存已知采样率/单声道的
    # 标准PCM文件，无格式转换或重采样，不修改其他成员负责的audio_io。
    sf.write(wav, 0.8 * signal, FS, subtype="PCM_16")
    recorded, sample_rate = sf.read(wav, dtype="float64")
    assert sample_rate == FS and recorded.shape == signal.shape
    decoded = demodulate(recorded, FC1, BAUD, FS)
    ok, decoded_payload = parse_frame(decoded)
    if not ok:
        raise RuntimeError("PCM16 WAV frame failed validation")
    recovered = bits_to_text(decoded_payload)
    bit_errors = int(np.count_nonzero(frame != decoded))
    assert recovered == args.text and bit_errors == 0

    broken = decoded.copy()
    if payload.size:
        broken[len(SYNC_WORD) + LENGTH_BITS] ^= 1
    else:
        broken[-1] ^= 1
    corruption_rejected = not parse_frame(broken)[0]
    assert corruption_rejected
    summary = dict(input_text=args.text, recovered_text=recovered,
                   payload_bytes=payload.size // 8, frame_bits=frame.size,
                   fs_hz=FS, carrier_hz=FC1, baud=BAUD,
                   duration_s=len(recorded) / FS, wav_subtype=sf.info(wav).subtype,
                   float_loopback_ok=bool(float_ok), wav_crc_ok=bool(ok),
                   wav_bit_errors=bit_errors, single_bit_corruption_rejected=corruption_rejected,
                   crc=dict(poly="0x07", init="0x00", refin=False, refout=False,
                            xorout="0x00", covers="length byte + payload bytes"),
                   scope="Offline, synchronized, frame-only PCM16 WAV; no chirp or acoustic transmission")
    (OUTPUT / "demo_result.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUTPUT / "demo_recovered.txt").write_text(recovered, encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=True))
    print("PASS: text, float waveform, PCM16 WAV and CRC; corruption rejected")


if __name__ == "__main__":
    main()
