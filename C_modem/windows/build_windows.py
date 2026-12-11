"""Build the offline runtime and installer; never uploads or signs releases."""
import argparse
import hashlib
from importlib import metadata
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iscc", type=Path, required=True)
    parser.add_argument("--work-dir", type=Path, default=ROOT.parent / "work/windows_v5_build")
    parser.add_argument("--output-dir", type=Path, default=ROOT.parent / "outputs/windows_v5")
    args = parser.parse_args()
    work, output = args.work_dir.resolve(), args.output_dir.resolve()
    if not work.is_relative_to(ROOT.parent) or not output.is_relative_to(ROOT.parent):
        parser.error("Build and output paths must stay inside the project parent")
    work.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    bundle = work / "dist/RoomSignal"
    assert bundle.resolve().is_relative_to(work)
    licenses = work / "third_party_licenses"
    licenses.mkdir(exist_ok=True)
    versions = {}
    for name in ("numpy", "scipy", "soundfile", "cffi", "pyinstaller", "pyinstaller-hooks-contrib"):
        dist = metadata.distribution(name)
        versions[name] = dist.version
        for entry in dist.files or []:
            if any(part.lower() in ("licenses", "license", "copying") for part in entry.parts) or entry.name.lower().startswith(("license", "copying")):
                file = Path(dist.locate_file(entry))
                if file.is_file():
                    destination = licenses / name / str(entry).replace("..", "parent")
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(file, destination)
    python_license = Path(sys.base_prefix) / "LICENSE.txt"
    if python_license.exists():
        shutil.copyfile(python_license, licenses / "PYTHON_LICENSE.txt")
    env = os.environ.copy()
    env["ROOM_SIGNAL_LICENSES_DIR"] = str(licenses)
    env["TEMP"] = str(work / "tmp")
    env["TMP"] = env["TEMP"]
    env["MPLCONFIGDIR"] = str(ROOT.parent / "cache/matplotlib")
    Path(env["TEMP"]).mkdir(exist_ok=True)
    def run(command, log):
        print("Running " + log, flush=True)
        with (work / log).open("w", encoding="utf-8") as stream:
            subprocess.run(command, cwd=ROOT, env=env, stdout=stream, stderr=subprocess.STDOUT, check=True)
    run([sys.executable, "-X", "utf8", "-m", "C_modem.build_live_v5"], "build_frontend.log")
    run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--distpath", str(work / "dist"),
         "--workpath", str(work / "analysis"), str(SOURCE / "room_signal.spec")], "pyinstaller.log")
    exe = bundle / "RoomSignal.exe"
    isolated = env.copy()
    isolated["PATH"] = str(Path(os.environ.get("SystemRoot", "C:/Windows")) / "System32")
    for key in list(isolated):
        if key.startswith(("PYTHON", "CONDA")):
            isolated.pop(key)
    print("Checking frozen executable without Python on PATH", flush=True)
    checked = subprocess.run([str(exe), "--self-test", "--output-dir", str(work / "frozen_selftest")],
                             cwd=work, env=isolated, capture_output=True, text=True, encoding="utf-8", timeout=90, check=True)
    (work / "frozen_selftest.json").write_text(checked.stdout, encoding="utf-8")
    run([str(args.iscc.resolve()), "/Qp", "/DBundleDir=" + str(bundle),
         "/DOutputDir=" + str(output), str(SOURCE / "installer.iss")], "inno_compile.log")
    installer = output / "RoomSignal-5.0.0-windows-x64-Setup.exe"
    sha = hashlib.sha256(installer.read_bytes()).hexdigest()
    (output / "SHA256SUMS.txt").write_text(sha + "  " + installer.name + "\n", encoding="ascii")
    report = dict(version="5.0.0",platform="Windows x64",python=sys.version.split()[0],packages=versions,
                  installer=installer.name,installer_bytes=installer.stat().st_size,installer_sha256=sha,
                  frozen_self_test=json.loads(checked.stdout),physical_microphone_tested=False,
                  independent_fresh_pc_tested=False,windows_authenticode_signed=False,
                  published=False)
    (output / "BUILD_MANIFEST.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"READY {installer} ({installer.stat().st_size:,} bytes)", flush=True)


if __name__ == "__main__":
    main()
