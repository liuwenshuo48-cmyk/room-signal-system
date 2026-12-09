"""Assemble the whole-project presentation from immutable member outputs."""
import csv
import hashlib
import json
import re
import shutil
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import correlate, correlation_lags, fftconvolve, welch
from scipy.io import wavfile

from C_modem.joint_integration import ROOT
from common.modem import build_frame, text_to_bits
from D1_fdm.fdm_v3.demo import receive
from D2_isi.recording_check import review_recordings


OUT = ROOT / "demo/Room_Signal_Project_v4"
A_ROOT = ROOT.parent / "work/A_role_review_20261204_v3/A_Role_Final_Submission"


def pack(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace("<", "\\u003c")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    assets = OUT / "assets"
    assets.mkdir(exist_ok=True)
    sources, checks = {}, {}
    def record(path):
        path = Path(path)
        tag = str(path.relative_to(ROOT)).replace("\\", "/") if path.is_relative_to(ROOT) else "A_package/" + str(path.relative_to(A_ROOT)).replace("\\", "/")
        sources[tag] = hashlib.sha256(path.read_bytes()).hexdigest()
        return path
    def table(path):
        with record(path).open(encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    def audio_asset(path, name):
        p = record(path)
        shutil.copyfile(p, assets / name)
        return "assets/" + name
    def envelope(wave, size=2400):
        count = (len(wave) + size - 1) // size
        blocks = np.pad(wave, (0, count * size - len(wave))).reshape(count, size)
        return dict(dt=size / 48000, low=np.round(blocks.min(1), 6).tolist(), high=np.round(blocks.max(1), 6).tolist())
    def spectrum(wave):
        f, p = welch(wave, fs=48000, nperseg=8192)
        idx = np.unique(np.searchsorted(f, np.geomspace(100, 12000, 180)))
        db = 10 * np.log10(np.maximum(p, 1e-30))
        return [[round(float(f[i]), 2), round(float(db[i] - db.max()), 3)] for i in idx]

    published = record(ROOT / "materials/C/15_html_demo/Room_Signal_Demo.html").read_text(encoding="utf-8")
    cases = json.loads(re.search(r"const DATA=(.*?);\nconst I=", published, re.S).group(1))
    recordings = review_recordings(("1204_C_d03_v2.wav", "1204_C_d20_v1.wav"))
    audio = []
    for row, key, name in zip(recordings, ("c03", "c20"), ("C_03m.wav", "C_2m.wav")):
        path = "data/raw/C/" + row["recording"]
        url = audio_asset(ROOT / path, name)
        assert sources[path] == row["recording_sha256"]
        audio.append(dict(id=key, path=path, sha256=sources[path], result=row, data=url))
    d1_path = "materials/D1/01_双路频分复用_v3/field/trial2.wav"
    url = audio_asset(ROOT / d1_path, "D1_dual.wav")
    sample_rate, signal = wavfile.read(ROOT / d1_path)
    assert sample_rate == 48000 and signal.ndim == 1
    decoded = [receive(signal.astype(float), fc) for fc in (4000, 7000)]
    archived = json.loads(record(ROOT / "materials/D1/01_双路频分复用_v3/field/trial2.json").read_text(encoding="utf-8-sig"))
    for actual, expected in zip(decoded, archived):
        assert (actual["ok"], actual["text"], actual["reason"]) == (expected["ok"], expected["text"], expected["reason"])
    audio.append(dict(id="d1", path=d1_path, sha256=sources[d1_path], result=decoded, data=url))
    baseline = table(ROOT / "materials/D2/01_bpsk_baseline/result_D2_ber_room_awgn_v1.csv")
    sweeps = table(ROOT / "materials/D2/03_ber_sweeps/result_D2_ber_sweeps_v1.csv")
    mitigation = table(ROOT / "materials/D2/04_echo_mitigation/result_D2_echo_mitigation_v1.csv")
    evidence = dict(audio=audio, baseline=baseline, sweeps=sweeps, mitigation=mitigation, sources=dict(sources))
    engine = (ROOT / "C_modem/project_engine_v4.js").read_text(encoding="utf-8")
    engine = engine.replace("/*__DATA__*/null", pack(cases)).replace("/*__EVIDENCE__*/null", pack(evidence))
    base_css = (ROOT / "C_modem/project_base_v4.css").read_text(encoding="utf-8")

    measured = {}
    for room in ("classroom", "corridor"):
        rows = table(A_ROOT / f"results/result_{room}_rt60.csv")
        times = np.array([float(r["T10"]) for r in rows])
        first = sorted((A_ROOT / f"{room}_ir").glob("*_ir.npy"))[0]
        h = np.load(record(first), allow_pickle=False)
        ir = envelope(h, 96)
        fr = table(A_ROOT / f"results/result_{room}_frequency_response.csv")
        f = np.array([float(r["Frequency_Hz"]) for r in fr])
        db = np.array([float(r["MeanPower_dB"]) for r in fr])
        edges = np.geomspace(100, 16000, 161)
        averaged = []
        for lo, hi in zip(edges[:-1], edges[1:]):
            band = db[(f >= lo) & (f < hi)]
            if len(band):
                averaged.append([round(float(np.sqrt(lo * hi)), 2), round(float(10 * np.log10(np.mean(10 ** (band / 10)))), 4)])
        measured[room] = dict(rt60_mean=float(times.mean()), rt60_sd=float(times.std(ddof=1)),
                              takes=rows, frequency=averaged, ir=ir, ir_file=first.name)
    sweep = audio_asset(A_ROOT / "processing_inputs/reference/sweep_only.wav", "A_sweep.wav")

    dry, fs = sf.read(record(ROOT / "B_reverb/inputs/dry.wav"))
    assert fs == 48000 and dry.ndim == 1
    dry_audio = audio_asset(ROOT / "B_reverb/inputs/dry.wav", "B_dry.wav")
    rt_rows = table(ROOT / "B_reverb/real_v1/real_rt60_results.csv")
    alignment = table(ROOT / "B_reverb/real_v1/alignment_check.csv")
    utilization = {}
    def snr(signal, ref):
        gain = np.dot(signal, ref) / (np.dot(signal, signal) + 1e-12)
        return float(10 * np.log10(np.sum(ref ** 2) / (np.sum((ref - gain * signal) ** 2) + 1e-12)))
    for room in ("classroom", "corridor"):
        folder = ROOT / "B_reverb/real_v1"
        h = np.load(record(folder / f"ir_{room}_mean.npy"), allow_pickle=False)
        y = np.load(record(folder / f"convolution_{room}.npy"), allow_pickle=False)
        expected = fftconvolve(dry, h)
        conv_error = float(np.max(np.abs(y - expected)))
        assert np.allclose(y, expected, rtol=1e-9, atol=1e-9)
        reverb, reverb_fs = sf.read(record(folder / f"reverb_{room}.wav"))
        restored, eq_fs = sf.read(record(folder / f"equalization/equalized_{room}.wav"))
        assert reverb_fs == eq_fs == fs and len(restored) == len(dry)
        row = next(r for r in alignment if r["Room"] == room)
        corr = correlate(y, dry, method="fft")
        lags = correlation_lags(len(y), len(dry)); mask = np.abs(lags) <= int(.1 * fs)
        delay = int(lags[mask][np.argmax(np.abs(corr[mask]))])
        aligned = np.pad(y, (max(-delay, 0), len(dry)))[max(delay, 0):max(delay, 0) + len(dry)]
        before, after = snr(aligned, dry), snr(restored, dry)
        assert abs(before - float(row["Correlation_aligned_SNR_dB"])) < 1e-7
        assert abs(after - float(row["Equalized_SNR_dB"])) < 1e-7
        energy = np.cumsum(h[::-1] ** 2)[::-1]
        edc = 10 * np.log10(np.maximum(energy / energy[0], 1e-15))
        t = np.arange(len(h)) / fs; fit = (edc <= -5) & (edc >= -15)
        slope = np.polyfit(t[fit], edc[fit], 1)[0]
        rt = next(r for r in rt_rows if r["Room"] == room and r["Measurement"] == "Representative IR" and r["Method"] == "T10")
        assert abs(-60 / slope - float(rt["RT60_s"])) < 1e-7
        utilization[room] = dict(rt60=float(rt["RT60_s"]), before_snr=before, after_snr=after,
            reverb_audio=audio_asset(folder / f"reverb_{room}.wav", f"B_reverb_{room}.wav"),
            equalized_audio=audio_asset(folder / f"equalization/equalized_{room}.wav", f"B_equalized_{room}.wav"),
            waveforms=[envelope(w) for w in (dry, reverb, restored)],
            spectra=[spectrum(w) for w in (dry, reverb, restored)],
            duration_s=[len(w) / fs for w in (dry, reverb, restored)])
        checks[room] = dict(convolution_max_error=conv_error, alignment_delay_samples=delay,
                            reference_snr_reproduced=True, representative_t10_reproduced=True)

    phase = table(ROOT / "materials/C/01_phase/phase_response.csv")
    analog = json.loads(record(ROOT / "materials/C/04_analog/analog_summary.json").read_text(encoding="utf-8"))
    crosstalk = table(ROOT / "materials/D1/01_双路频分复用_v3/results/sweep.csv")
    with np.load(record(ROOT / "materials/C/04_analog/modulation_data.npz")) as arrays:
        keep = arrays["time_s"] < .008
        modulation = dict(t=(arrays["time_s"][keep] * 1000).tolist(),
                          message=arrays["message"][keep].tolist(), tx=arrays["transmitted"][keep].tolist())
    project = dict(measured=measured, sweep_audio=sweep, dry_audio=dry_audio, utilization=utilization,
                   phase=phase, analog=analog, modulation=modulation, crosstalk=crosstalk,
                   frame_bits="".join(map(str, build_frame(text_to_bits("OUC")).tolist())), checks=checks)
    template = (ROOT / "C_modem/project_v4.html").read_text(encoding="utf-8")
    html = template.replace("/*__BASE_STYLE__*/", base_css).replace("/*__ENGINE__*/", engine).replace("/*__PROJECT__*/null", pack(project))
    (OUT / "index.html").write_bytes(html.encode("utf-8"))
    for name in ("rough.js", "LICENSE"):
        shutil.copyfile(ROOT / f"C_modem/vendor/roughjs/{name}", assets / ("rough.js" if name == "rough.js" else "roughjs-LICENSE.txt"))
    asset_manifest = {p.name:dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in assets.iterdir() if p.is_file()}
    assert all(v["bytes"] < 10_000_000 for v in asset_manifest.values())
    (OUT / "provenance.json").write_text(json.dumps(dict(sources=sources, assets=asset_manifest,
        index_sha256=hashlib.sha256((OUT / "index.html").read_bytes()).hexdigest(), checks=checks,
        animation="Schematic timing only; receiver outputs are archived computed cases, not a live measurement",
        browser_visual_review=False), ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
    print(f"Built {OUT}; HTML {(OUT / 'index.html').stat().st_size:,} bytes; {len(asset_manifest)} local assets")


if __name__ == "__main__":
    main()
