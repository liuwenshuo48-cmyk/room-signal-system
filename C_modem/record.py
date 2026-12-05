r"""录音入口：用户手动运行时才打开麦克风，不自动播放。

列设备：.venv\Scripts\python.exe -m C_modem.record --list-devices
录音：.venv\Scripts\python.exe -m C_modem.record --seconds 15
输出：data/raw/C/中的唯一版本48kHz单声道PCM16 WAV及设备元数据JSON。
"""

import argparse
import json
import math
import re

import numpy as np

from common.constants import FS
from C_modem.field_trials import ROOT, new_id, save_pcm16, write_json


def main():
    parser = argparse.ArgumentParser(description="Manually record a phone-playback trial; microphone opens only when run")
    parser.add_argument("--list-devices", action="store_true", help="Read device inventory without recording")
    parser.add_argument("--seconds", type=float, default=15)
    parser.add_argument("--device", help="Input device index or name; default is system input")
    parser.add_argument("--name", help="New version name; never overwrites a previous recording")
    args = parser.parse_args()
    import sounddevice as sd
    if args.list_devices:
        devices = [dict(index=i, name=item["name"], max_input_channels=item["max_input_channels"],
                        default_samplerate=item["default_samplerate"])
                   for i, item in enumerate(sd.query_devices()) if item["max_input_channels"] > 0]
        print(json.dumps(dict(default_input=int(sd.default.device[0]), input_devices=devices),
                         indent=2, ensure_ascii=True))
        return
    if not math.isfinite(args.seconds) or not 1 <= args.seconds <= 120:
        parser.error("Recording duration must be between 1 and 120 seconds")
    name = args.name or new_id("record")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
        parser.error("Name must use letters, digits, underscore or hyphen")
    folder = ROOT / "data" / "raw" / "C"
    wav, sidecar = folder / f"{name}.wav", folder / f"{name}.json"
    if wav.exists() or sidecar.exists():
        parser.error("Recording version exists; choose another --name")
    device = int(args.device) if args.device is not None and args.device.isdigit() else args.device
    try:
        info = sd.query_devices(device, "input")
        sd.check_input_settings(device=device, channels=1, dtype="float32", samplerate=FS)
        print("Recording now. Wait about 3 seconds, play ONE phone WAV, then leave at least 3 seconds of room noise.", flush=True)
        recording = sd.rec(round(args.seconds * FS), samplerate=FS, channels=1,
                           dtype="float32", device=device, blocking=True).reshape(-1)
        status = sd.get_status()
        save_pcm16(wav, recording)
        metadata = dict(schema="C_capture_v1", recording_id=name, source="microphone",
                        device_name=info["name"], requested_device=args.device,
                        fs_hz=FS, channels=1, samples=int(recording.size),
                        duration_s=recording.size / FS, input_overflow=bool(status.input_overflow),
                        callback_status=str(status), peak=float(np.max(np.abs(recording), initial=0)),
                        near_full_scale_fraction=float(np.mean(np.abs(recording) >= 0.999)))
        write_json(sidecar, metadata)
    except (sd.PortAudioError, ValueError, OSError) as error:
        sd.stop()
        parser.error(str(error))
    except KeyboardInterrupt:
        sd.stop()
        raise SystemExit("Recording interrupted; check output files and use a new version name before retrying")
    print(json.dumps(dict(wav=str(wav), metadata=str(sidecar), input_overflow=metadata["input_overflow"]),
                     indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
