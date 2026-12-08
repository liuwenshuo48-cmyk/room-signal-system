"""一键复现 D2 五组实验，输出表格和图到一个新的结果目录。

在仓库根目录运行 python -m D2_isi.run_all。
输入为随素材包交付的 A 教室冲激响应及仓库中已有的 C 原始录音。
"""

import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
IR_PATH = ROOT / "materials" / "D2" / "inputs" / "classroom_pos1_new_take1_aligned_ir.npy"
IR_DIGEST = "339d8d42dd495464e2b4de60736ec8e3ff3cbbf8e7931a273497781960cc64ea"
OUTPUT_PARENT = ROOT.parent / "D2_reproduced"
STAGES = (
    ("01_bpsk_baseline", "D2_isi.ber_experiment"),
    ("02_phase_diagnostic", "D2_isi.phase_experiment"),
    ("03_ber_sweeps", "D2_isi.ber_sweeps"),
    ("04_echo_mitigation", "D2_isi.mitigation_experiment"),
    ("05_recording_check", "D2_isi.recording_check"),
)


def run_all(output_parent: Path) -> Path:
    if hashlib.sha256(IR_PATH.read_bytes()).hexdigest() != IR_DIGEST:
        raise ValueError("The packaged classroom impulse response does not match its SHA-256 digest.")
    output_parent = output_parent.resolve()
    output_parent.mkdir(parents=True, exist_ok=True)
    prefix = ".d2-stage-"
    with TemporaryDirectory(dir=output_parent, prefix=prefix) as temporary:
        stage = Path(temporary).resolve()
        if stage.parent != output_parent:
            raise ValueError("Expected a staging directory inside the selected output directory.")
        results = stage / "results"
        for folder, module in STAGES:
            print(f"\n[{folder}]", flush=True)
            command = [sys.executable, "-B", "-m", module, "--output-dir", str(results / folder)]
            if module != "D2_isi.recording_check":
                command.extend(("--ir", str(IR_PATH)))
            subprocess.run(command, cwd=ROOT, check=True)
        destination = output_parent / f"run_{stage.name.removeprefix(prefix)}"
        results.rename(destination)
    return destination


def main() -> None:
    parser = argparse.ArgumentParser(description="Reproduce all five D2 experiments from the archived inputs.")
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_PARENT,
                        help="Parent directory for the completed run")
    args = parser.parse_args()
    completed = run_all(args.output_dir)
    print(f"\nD2 reproduction complete: {completed}")


if __name__ == "__main__":
    main()
