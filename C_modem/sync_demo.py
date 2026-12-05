r"""用途：生成带前导的发送WAV，模拟延迟/固定相位/白噪声并自动解码。

运行：.venv\Scripts\python.exe -m C_modem.sync_demo
实测文件解码：同上命令加 --receive "录音.wav"（须48kHz单声道WAV）。
输出：materials/C/03_sync/；本脚本不会启动麦克风或播放音频。
"""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.signal import hilbert
import soundfile as sf

from common.constants import BAUD, FC1, FRAME_SILENCE, FS, MAX_PAYLOAD_BYTES, PREAMBLE_DURATION
from C_modem.sync import make_packet, receive_packet


OUTPUT = Path(__file__).resolve().parents[1] / "materials" / "C" / "03_sync"
SEED = 20261204


def simulate_recording(packet, delay_samples, phase_deg, snr_db, gain, rng):
    """仅供C同步验证：用Hilbert解析信号施加固定相位差，然后延迟和加白噪声。

    SNR参考相移/增益后整包平均功率（包含包内0.1s静音），不含包外空白。
    接收函数不接触这些真实扰动参数，不替代D2的房间信道/BER实验。
    """
    shifted = gain * np.real(hilbert(packet) * np.exp(1j * np.deg2rad(phase_deg)))
    power = float(np.mean(shifted ** 2))
    recording = np.concatenate((np.zeros(delay_samples), shifted, np.zeros(round(0.25 * FS))))
    if snr_db is not None:
        sigma = np.sqrt(power / 10 ** (snr_db / 10))
        recording += rng.normal(0, sigma, recording.size)
    return recording


def main():
    parser = argparse.ArgumentParser(description="Chirp detection and fixed-phase correction")
    parser.add_argument("--text", default="你好，房间！Hello, room!")
    parser.add_argument("--receive", type=Path, help="Decode one 48 kHz mono WAV instead of simulation")
    args = parser.parse_args()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    if args.receive is not None:
        recording, fs = sf.read(args.receive, dtype="float64")
        if fs != FS or recording.ndim != 1:
            parser.error("Expected a 48 kHz mono WAV; convert recording before decoding")
        result = receive_packet(recording)
        result["input_file"] = str(args.receive)
        (OUTPUT / "received_result.json").write_text(
            json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        # 失败时写空文本，避免上一次成功结果被误认作本次输出。
        (OUTPUT / "received_text.txt").write_text(result["text"], encoding="utf-8")
        print(json.dumps(result, indent=2, ensure_ascii=True))
        if not result["ok"]:
            raise SystemExit(1)
        return

    if len(args.text.encode("utf-8")) > MAX_PAYLOAD_BYTES:
        parser.error("Text exceeds 255 UTF-8 bytes")
    packet = make_packet(args.text)
    padding = np.zeros(round(0.3 * FS))
    sf.write(OUTPUT / "transmit_with_preamble.wav",
             np.concatenate((padding, 0.8 * packet, padding)), FS, subtype="PCM_16")

    delay_samples, phase_deg, snr_db, gain = 6588, 73.0, 10.0, 0.6
    recording = simulate_recording(packet, delay_samples, phase_deg, snr_db,
                                   gain, np.random.default_rng(SEED))
    scale = 0.9 / max(1.0, float(np.max(np.abs(recording))))
    recording *= scale
    path = OUTPUT / "simulated_recording.wav"
    sf.write(path, recording, FS, subtype="PCM_16")
    loaded, fs = sf.read(path, dtype="float64")
    assert fs == FS
    result = receive_packet(loaded)  # 不传入真实延迟/相位。
    assert result["ok"] and result["text"] == args.text, result
    expected_frame_start = delay_samples + round((PREAMBLE_DURATION + FRAME_SILENCE) * FS)
    result.update(input_text=args.text, seed=SEED, fs_hz=FS, carrier_hz=FC1, baud=BAUD,
                  true_delay_samples=delay_samples, true_phase_deg=phase_deg,
                  packet_snr_db=snr_db, channel_gain=gain, wav_scale=scale,
                  timing_error_samples=result["frame_start_sample"] - expected_frame_start,
                  scope="Synthetic constant phase, delay and AWGN; PCM16 file roundtrip; no acoustic test")
    (OUTPUT / "sync_demo_result.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUTPUT / "recovered_text.txt").write_text(result["text"], encoding="utf-8")
    print(json.dumps(result, indent=2, ensure_ascii=True))
    print("PASS: automatic packet detection and fixed-phase correction from simulated PCM16 WAV")


if __name__ == "__main__":
    main()
