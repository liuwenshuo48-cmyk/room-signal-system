"""Prepare traceable plotting data; keep original numerical results and recordings unchanged."""
from pathlib import Path
import csv
import hashlib
import json

import numpy as np
from scipy.stats import binomtest
from scipy.signal import butter, sosfiltfilt

from common.constants import FS, BAUD, FC1
from C_modem.field_trials import rebuild_index, load_standard_wav
from common.modem import build_frame, text_to_bits

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / "materials/C/11_research_release"


def write_csv(path, rows):
    with Path(path).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def load_csv(path):
    with Path(path).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def prepare():
    out = RELEASE / "data"; out.mkdir(parents=True, exist_ok=True)
    s = rebuild_index()
    latest = {}
    for path in sorted((ROOT / "C_modem/results/field_trials").glob("*_rx.json")):
        v = json.loads(path.read_text(encoding="utf-8"))
        if v.get("schema") == "C_field_rx_v1" and v["trial"]["source"] == "acoustic":
            latest[v["input_sha256"]] = v
    records = list(latest.values())
    known = [v for v in records if v["trial"]["distance_m"] is not None]
    assert len(records) == 25 and len(known) == 24
    manifest = {"recordings_total": len(records), "known_condition_recordings": len(known),
                "unknown_distance_recordings": 1, "uses_all_original_and_additional_trials": True,
                "distance_groups": [], "volume_groups": [], "batches": [], "failure_groups": [],
                "statistics": "Nominal 95% exact binomial intervals; independent equal-rate Bernoulli assumption; nonrandomized recording batches"}
    def summary(g, key):
        n, k = g["trials"], g["message_successes"]
        ci = binomtest(k, n).proportion_ci(method="exact")
        return {"condition": g[key], "n": n, "k": k, "p": k/n,
                "ci_low": float(ci.low), "ci_high": float(ci.high),
                "payload_errors": g["payload_bit_errors"] if g["payload_bits_compared"] else None,
                "payload_bits": g["payload_bits_compared"], "ber_unavailable": g["ber_unavailable_trials"]}
    for kind, key, predicate in (("distance_groups", "distance_m", lambda g: g["volume_percent"] == 50),
                                 ("volume_groups", "volume_percent", lambda g: g["distance_m"] == 1)):
        gs = [g for g in s["groups"] if g["source"] == "acoustic" and g["distance_m"] is not None and predicate(g)]
        manifest[kind] = [summary(g, key) for g in sorted(gs, key=lambda g: g[key])]
        write_csv(out / f"{kind}.csv", manifest[kind])
    originals = {0.3: {f"1204_C_d03_v{i}.wav" for i in (2,3,4)},
                 1: {f"1204_C_d10_v{i}.wav" for i in (1,2,3)},
                 2: {f"1204_C_d20_v{i}.wav" for i in (1,2,3)}}
    for distance in (0.3, 1, 2):
        for batch in ("original", "additional"):
            rs = [v for v in known if v["trial"]["distance_m"] == distance and v["trial"]["volume_percent"] == 50
                  and (Path(v["trial"]["input_file"]).name in originals[distance]) == (batch == "original")]
            assert len(rs) == 3
            k = sum(v["trial"]["crc_ok"] and v["trial"]["text_matches"] for v in rs)
            ci = binomtest(k, 3).proportion_ci(method="exact")
            manifest["batches"].append(dict(distance_m=distance, batch=batch, n=3, k=k,
                                              p=k/3, ci_low=float(ci.low), ci_high=float(ci.high)))
    for d, volume in ((0.3,50),(1,30),(1,50),(1,70),(2,50)):
        ts = [v["trial"] for v in known if v["trial"]["distance_m"] == d and v["trial"]["volume_percent"] == volume]
        counts = dict(success=0, synchronization_failure=0, invalid_frame=0)
        for t in ts:
            if t["crc_ok"] and t["text_matches"]: counts["success"] += 1
            elif t["reason"] in ("no reliable preamble", "sync word mismatch", "incomplete header", "no signal"):
                counts["synchronization_failure"] += 1
            else: counts["invalid_frame"] += 1
        manifest["failure_groups"].append(dict(distance_m=d, volume_percent=volume, n=len(ts), **counts))
    flat=[]
    for v in records:
        t=v["trial"]
        flat.append(dict(recording=Path(t["input_file"]).name, distance_m=t["distance_m"],
                         volume_percent_estimate=t["volume_percent"], success=bool(t["crc_ok"] and t["text_matches"]),
                         failure_reason=t["reason"], payload_errors=t["payload_bit_errors"],
                         payload_bits=t["payload_bits_compared"], payload_ber=t["payload_ber"],
                         peak=t["peak"], near_full_scale_fraction=t["near_full_scale_fraction"],
                         input_overflow=t["input_overflow"], input_sha256=v["input_sha256"]))
    write_csv(out / "acoustic_recordings.csv", flat)
    write_csv(out / "distance_batches.csv", manifest["batches"])
    write_csv(out / "failure_groups.csv", manifest["failure_groups"])
    # Compact plotting arrays are derived from existing saved numerical outputs.
    with np.load(ROOT / "materials/C/04_analog/modulation_data.npz") as z:
        t=z["time_s"]; time_mask=t<=0.01; f=z["frequency_hz"]; freq_mask=np.abs(f)<=6000
        np.savez_compressed(out/"analog.npz", time_s=t[time_mask], message=z["message"][time_mask],
                            transmitted=z["transmitted"][time_mask], frequency_hz=f[freq_mask],
                            message_spectrum=z["message_spectrum"][freq_mask], modulated_spectrum=z["modulated_spectrum"][freq_mask])
        middle=(t>=1)&(t<=1.01)
        phases={}
        filt=butter(6,1200,fs=FS,output='sos')
        for degrees in (0,30,60,90):
            y=sosfiltfilt(filt,2*z['transmitted']*np.cos(2*np.pi*FC1*t+np.deg2rad(degrees)))
            phases[f'recovered_{degrees}']=y[middle]
        np.savez_compressed(out/'phase_440_waveforms.npz',time_ms=(t[middle]-1)*1000,
                            message=z['message'][middle],**phases)
    manifest["analog"] = json.loads((ROOT/"materials/C/04_analog/analog_summary.json").read_text(encoding="utf-8"))
    manifest["pulse"] = json.loads((ROOT/"materials/C/05_pulse/pulse_summary.json").read_text(encoding="utf-8"))
    phase=load_csv(ROOT/"materials/C/01_phase/phase_response.csv")
    np.savez_compressed(out/"phase.npz", degrees=np.array([float(r["phase_deg"]) for r in phase]),
                        gain=np.array([float(r["simulated_gain"]) for r in phase]),
                        amplitude=np.array([float(r["simulated_rms_ratio"]) for r in phase]))
    with np.load(ROOT/"materials/C/01_phase/waveforms.npz") as z:
        mask=(z["time_s"]>=0.2)&(z["time_s"]<=0.23)
        np.savez_compressed(out/"two_tone.npz", **{k:z[k][mask] for k in z.files if k!='transmitted'})
    for offset,duration in ((1,2),(5,1),(20,.4)):
        with np.load(ROOT/f"materials/C/04_analog/beat_{offset}_hz_data.npz") as z:
            mask=(z["time_s"]>=1)&(z["time_s"]<=1+duration)
            np.savez_compressed(out/f"beat_{offset}.npz", **{k:z[k][mask] for k in z.files})
    with np.load(ROOT/"materials/C/05_pulse/baseband_data.npz") as z:
        n=12*round(FS/BAUD)+1
        np.savez_compressed(out/"pulse_waveform.npz",time_s=z["time_s"][:n],rectangular=z["rectangular_baseband"][:n],smoothed=z["smoothed_baseband"][:n])
    psd=load_csv(ROOT/"materials/C/05_pulse/psd_all_frequencies.csv")
    f=np.array([float(r["frequency_hz"]) for r in psd]);rect=np.array([float(r["rectangular_unit_power_psd"]) for r in psd]);sm=np.array([float(r["smoothed_unit_power_psd"]) for r in psd])
    order=np.argsort(np.abs(f-FC1));dist=np.abs(f-FC1)[order];radius,starts=np.unique(dist,return_index=True)
    rc=np.cumsum(np.add.reduceat(rect[order],starts))/rect.sum();sc=np.cumsum(np.add.reduceat(sm[order],starts))/sm.sum()
    np.savez_compressed(out/"pulse_spectrum.npz",frequency_hz=f,rectangular=rect,smoothed=sm,radius_hz=radius,rectangular_cumulative=rc,smoothed_cumulative=sc)
    # A declared successful example; all failures remain in aggregate statistics.
    example=next(v for v in known if Path(v["trial"]["input_file"]).name=='1204_C_d03_extra_v1.wav')
    x=load_standard_wav(example["trial"]["input_file"]);r=example["receiver"];a=r["frame_start_sample"]
    nbits=r["frame_bits"];data=x[a:a+nbits*round(FS/BAUD)]
    symbols=(data*np.exp(-2j*np.pi*FC1*np.arange(data.size)/FS)).reshape(nbits,-1).sum(axis=1)*np.exp(-1j*np.deg2rad(r["phase_deg"]))
    norm=float(np.mean(np.abs(symbols[:16].real)));scores=symbols.real/norm
    expected=build_frame(text_to_bits('OUC'));assert np.array_equal((scores>0).astype(np.int8),expected)
    bins=x.reshape(-1,48)
    np.savez_compressed(out/"successful_capture.npz",time_s=(np.arange(len(bins))+.5)*.001,
                        minimum=bins.min(axis=1),maximum=bins.max(axis=1),symbol_scores=scores,
                        expected_symbols=2*expected-1)
    manifest["example"]={"recording":Path(example["trial"]["input_file"]).name,
                         "packet_start_s":r["preamble_start_sample"]/FS,"frame_start_s":a/FS,
                         "packet_end_s":(a+data.size)/FS,"phase_deg":r["phase_deg"],
                         "waveform_display":"Entire recording represented by nonoverlapping 1 ms min/max bins; no raw audio in release"}
    quality=[]
    for i in (1,2,3):
        v=next(v for v in known if Path(v["trial"]["input_file"]).name==f'1204_C_d03_extra_v{i}.wav')
        x=load_standard_wav(v["trial"]["input_file"]);ix=np.flatnonzero(np.abs(x)>=.999)
        center=int(ix[0]) if len(ix) else v["receiver"]["preamble_start_sample"]+round(.07*FS)
        a=max(0,center-round(.0015*FS));b=min(len(x),center+round(.0015*FS)+1)
        np.savez_compressed(out/f"quality_{i}.npz",time_ms=(np.arange(a,b)-center)/FS*1000,signal=x[a:b])
        quality.append(dict(recording=Path(v["trial"]["input_file"]).name,near_full_scale_samples=int(len(ix)),
                            window_start_s=a/FS,window_end_s=b/FS,window_selection="first near-full-scale sample" if len(ix) else "0.07 s into preamble"))
    manifest["quality_windows"]=quality
    hashes={}
    for path in sorted(out.glob('*')):
        if path.is_file() and path.suffix in ('.csv','.npz'):
            hashes[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
    manifest["derived_data_sha256"]=hashes
    (out/"research_data.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    return manifest


if __name__=='__main__':
    print(json.dumps({k:v for k,v in prepare().items() if k in ('recordings_total','known_condition_recordings')},indent=2))
