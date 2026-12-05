r"""发送端：生成版本化手机播放WAV及参考JSON，不自动播放。

运行：.venv\Scripts\python.exe -m C_modem.tx --text OUC
输出：materials/C/06_tools/tx/，同名已存在时拒绝覆盖。
"""

import argparse
import json
import re

import numpy as np

from common.constants import FS, FC1, BAUD
from C_modem.sync import make_packet
from C_modem.field_trials import TOOLS, file_digest, new_id, save_pcm16, write_json


def main():
    parser = argparse.ArgumentParser(description="Generate one phone-playback BPSK WAV and reference manifest")
    parser.add_argument("--text", default="OUC")
    parser.add_argument("--name", help="New version name, using letters/digits/underscore/hyphen")
    parser.add_argument("--fc", type=float, default=FC1)
    parser.add_argument("--baud", type=float, default=BAUD)
    args = parser.parse_args()
    name = args.name or new_id("tx")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
        parser.error("Name must use letters, digits, underscore or hyphen")
    folder = TOOLS / "tx"
    wav, manifest = folder / f"{name}.wav", folder / f"{name}.json"
    if wav.exists() or manifest.exists():
        parser.error("Output version already exists; choose a new --name")
    try:
        packet = make_packet(args.text, args.fc, args.baud)
        padding = np.zeros(round(0.3 * FS))
        signal = np.concatenate((padding, 0.8 * packet, padding))
        save_pcm16(wav, signal)
        reference = dict(schema="C_tx_v1", transmission_id=name, text=args.text,
                         payload_bytes=len(args.text.encode("utf-8")), fs_hz=FS,
                         carrier_hz=args.fc, baud=args.baud, duration_s=len(signal) / FS,
                         wav=str(wav), wav_sha256=file_digest(wav), amplitude=0.8,
                         outer_silence_each_s=0.3,
                         note="Rectangular BPSK with chirp; no acoustic success claimed")
        write_json(manifest, reference)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(json.dumps(dict(wav=str(wav), reference=str(manifest), duration_s=reference["duration_s"]),
                     indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
