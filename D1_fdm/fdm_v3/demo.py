"""D1 offline FDM experiments. Run python demo.py --help."""
import argparse
import csv
import io
import json
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfreqz

from common.fdm import bandpass, fdm_mix, crosstalk_db
from common.constants import BAUD, FC1, FC2, FS
from common.modem import build_frame, demodulate, modulate, text_to_bits
from .d1_sync import make_packet, receive_packet

messages = ("OUC", "HELLO")
carriers = (FC1, FC2)
out = Path(__file__).resolve().parent / "results"


def band(fc, width, order):
    # Final single-pass bandpass order is twice scipy's prototype order.
    return butter(order // 2, [fc-width, fc+width], btype="bandpass", fs=FS, output="sos")


def pad(x, size):
    return np.pad(x, (0, size-len(x)))


def receive(x, fc):
    wide = bandpass(x, fc, 2300, 4)
    sync = receive_packet(wide, fc)
    start = sync["frame_start_sample"]
    if start is None:
        return sync
    # Keep chirp for acquisition, use narrow BPSK branch after the silent gap.
    narrow = bandpass(x, fc, 250, 4)
    wide[start:] = narrow[start:]
    return receive_packet(wide, fc)


def sweep():
    frames = [build_frame(text_to_bits(m)) for m in messages]
    rows = []
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    for order in (2, 4, 8):
        curves = [[], []]
        for gap in (500, 1000, 2000, 3000):
            freqs = [FC1, FC1+gap]
            waves = [modulate(bits, fc, BAUD) for bits, fc in zip(frames, freqs)]
            # Silence before and after both frames keeps filter edges off the data.
            waves = [np.pad(pad(w, max(map(len, waves))), FS//10) for w in waves]
            for i, fc in enumerate(freqs):
                own, leak = [bandpass(waves[j], fc, 250, order) for j in (i, 1-i)]
                window = slice(FS//10, FS//10+min(map(len, frames))*(FS//BAUD))
                db = crosstalk_db(own[window], leak[window])
                body = (own+leak)[FS//10:][:len(frames[i])*(FS//BAUD)]
                errors = int(np.count_nonzero(demodulate(body, fc, BAUD) != frames[i]))
                rows.append((order, gap, i+1, db, errors, len(frames[i]), errors/len(frames[i])))
                curves[i].append(db)
        for i, ax in enumerate(axes):
            ax.plot([0.5,1,2,3], curves[i], "o-", label=f"Order {order}")
            ax.set(title=f"Receiver {i+1}", xlabel="Spacing (kHz)")
    axes[0].set_ylabel("Interference / desired power (dB)")
    axes[1].legend()
    fig.tight_layout()
    fig.savefig(out/"crosstalk.svg")
    with (out/"sweep.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow("bandpass_order,gap_hz,receiver,leak_db,frame_errors,frame_bits,ber".split(","))
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--a-zip", type=Path)
    parser.add_argument("--recording", type=Path, help="48 kHz mono WAV")
    args = parser.parse_args()
    out.mkdir(exist_ok=True)
    if args.recording:
        fs, x = wavfile.read(args.recording)
        if fs != FS or x.ndim != 1:
            parser.error("Expected mono 48000 Hz WAV")
        pair = [receive(x.astype(float), fc) for fc in carriers]
        print(json.dumps(pair, indent=2))
        return 0 if all(result["ok"] for result in pair) else 1
    sweep()
    waves = [make_packet(m, fc) for m, fc in zip(messages, carriers)]
    x = np.pad(fdm_mix(waves), FS//2)
    pcm = np.rint(x * (0.8*32767/max(abs(x)))).astype(np.int16)
    wavfile.write(out/"play.wav", FS, pcm)
    _, pcm = wavfile.read(out/"play.wav")
    x = pcm.astype(float)/32768
    fig, axes = plt.subplots(2, 1, figsize=(9, 6))
    f = np.fft.rfftfreq(len(x), 1/FS)
    spec = abs(np.fft.rfft(x))
    axes[0].plot(f, 20*np.log10(np.maximum(spec/spec.max(),1e-7)))
    for fc in carriers:
        axes[0].axvline(fc, ls=":", label=f"{fc} Hz")
        f, h = sosfreqz(band(fc,125,4), worN=32768, fs=FS)
        axes[1].plot(f, 40*np.log10(np.maximum(abs(h),1e-8)), label=f"{fc} Hz")
        axes[1].axvspan(fc-125,fc+125,alpha=.15)
    for ax, title in zip(axes, ["PCM spectrum (dB relative to peak)", "Two-pass response (dB); shaded design passbands"]):
        ax.set(xlim=(2300,8700), ylim=(-100,5), xlabel="Frequency (Hz)", title=title)
        ax.legend()
    fig.tight_layout()
    fig.savefig(out/"spectrum_response.svg")
    results = {"pcm_loopback":[receive(x,fc) for fc in carriers]}
    if args.a_zip:
        with zipfile.ZipFile(args.a_zip) as archive:
            for name in sorted(archive.namelist()):
                if name.endswith("_ir.npy"):
                    fs, wav = wavfile.read(io.BytesIO(archive.read(name[:-3]+"wav")))
                    h = np.load(io.BytesIO(archive.read(name)))
                    if fs != FS or h.ndim != 1 or wav.shape != h.shape:
                        raise ValueError(name)
                    y = fftconvolve(x,h)
                    results[name] = [receive(y,fc) for fc in carriers]
    (out/"decode.json").write_text(json.dumps(results,indent=2))
    for name, pair in results.items():
        print(name, [r["text"] if r["ok"] else r["reason"] for r in pair])
    assert all(r["ok"] and r["text"]==m for r,m in zip(results["pcm_loopback"],messages))


if __name__ == "__main__":
    raise SystemExit(main())


