"""Recreate all six final IRs from archived aligned PCM16 WAV inputs.
Run from repository root: python -m A_ir.reproduce_ir
Outputs: data/processed/ir_reproduced/ (does not overwrite originals).
"""
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from common.channel import estimate_ir
from common.constants import FS, SWEEP_DURATION

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data/processed/A_inputs"
OUT = ROOT / "data/processed/ir_reproduced"
EXPECTED = ROOT / "data/processed/ir"

def read_pcm(path):
    fs, x = wavfile.read(path)
    if fs != FS or x.ndim != 1 or x.dtype != np.int16:
        raise ValueError(f"Expected {FS} Hz mono PCM16: {path}")
    return x.astype(np.float64) / 32768

def main():
    ref = read_pcm(INPUT / "sweep_only.wav")
    assert len(ref) == round(SWEEP_DURATION * FS)
    OUT.mkdir(parents=True, exist_ok=True)
    for room in ("classroom", "corridor"):
        paths = sorted((INPUT / room).glob("*_aligned.wav"))
        assert len(paths) == 3
        for path in paths:
            rec = read_pcm(path)
            assert len(rec) == len(ref) + 6 * FS
            full = estimate_ir(rec, ref, FS)
            peak = int(np.argmax(np.abs(full)))
            ir = full[max(0, peak-round(0.005*FS)):peak+3*FS]
            assert len(ir) == 144240 and np.isfinite(ir).all()
            name = path.stem + "_ir"
            original = np.load(EXPECTED / (name + ".npy"))
            np.testing.assert_allclose(ir, original, rtol=1e-7, atol=1e-9)
            np.save(OUT / (name + ".npy"), ir)
            wavfile.write(OUT / (name + ".wav"), FS,
                          np.clip(np.floor(ir*32768), -32768, 32767).astype(np.int16))
            print(f"PASS {name}: {len(ir)} samples; max error={np.max(np.abs(ir-original)):.3g}")

if __name__ == "__main__":
    main()
