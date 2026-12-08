"""Build a standalone bilingual viewer of verified simulation cases."""
import hashlib
import json
from pathlib import Path

import numpy as np

from C_modem.joint_demo import compute_case
from C_modem.joint_integration import ROOT


def main():
    packaged = ROOT / "materials/D2/inputs/classroom_pos1_new_take1_aligned_ir.npy"
    models = [("unit", "Unit channel", "单位信道", None),
              ("classroom1", "Classroom 1", "教室 1", packaged)]
    external = ROOT.parent / "work/A_role_review_20261204_v3/A_Role_Final_Submission"
    for path in sorted(external.rglob("*_ir.npy")):
        if path.name == packaged.name:
            continue
        room = "classroom" if "classroom" in path.name else "corridor"
        number = path.stem.split("take")[-1].split("_")[0]
        models.append((room + number, f"{room.title()} {number}", f"{'教室' if room == 'classroom' else '走廊'} {number}", path))
    cases = []
    for key, en, zh, path in models:
        for snr in (None, 30, 15, 0, -15, -30):
            data, signals = compute_case(path, snr)
            plots = []
            for signal in signals:
                size = 384  # 8 ms extrema envelope; never sample carriers directly.
                count = (len(signal) + size - 1) // size
                blocks = np.pad(signal, (0, count * size - len(signal))).reshape(count, size)
                plots.append(dict(dt=size / 48000, low=np.round(blocks.min(axis=1), 5).tolist(),
                                  high=np.round(blocks.max(axis=1), 5).tolist()))
            cases.append(dict(model=key, snr=snr, result=data, plots=plots))
        print(f"Computed {en}", flush=True)
    payload = dict(models=[dict(id=x[0], en=x[1], zh=x[2]) for x in models], cases=cases,
                   chart_definition="8 ms min/max envelopes; per-panel amplitude scales; arbitrary units")
    template = (ROOT / "C_modem/demo_viewer.html").read_text(encoding="utf-8")
    packed = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    html = template.replace("/*__DEMO_DATA__*/null", packed.replace("<", "\\u003c"))
    out = ROOT / "materials/C/15_html_demo"
    out.mkdir(parents=True, exist_ok=True)
    (out / "Room_Signal_Demo.html").write_bytes(html.encode("utf-8"))
    (out / "build_manifest.json").write_text(json.dumps(dict(case_count=len(cases),
        html_sha256=hashlib.sha256(html.encode()).hexdigest(),
        ir_hashes={x['result']['ir']: x['result']['ir_sha256'] for x in cases}), indent=2), encoding="utf-8")
    print(out / "Room_Signal_Demo.html")


if __name__ == "__main__":
    main()
