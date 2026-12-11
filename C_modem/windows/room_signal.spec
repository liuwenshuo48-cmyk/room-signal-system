# Windows x64 folder bundle; no developer environment or recordings included.
from pathlib import Path
import os
from PyInstaller.utils.hooks import collect_all

base = Path(SPECPATH).resolve()
root = base.parents[1]
licenses = Path(os.environ["ROOM_SIGNAL_LICENSES_DIR"])
extra_data, extra_binaries, extra_imports = collect_all("_soundfile_data")
a = Analysis(
    [str(base / "launcher.py")], pathex=[str(root)],
    binaries=extra_binaries,
    datas=[(str(root / "demo/Room_Signal_Project_v5"), "demo/Room_Signal_Project_v5"),
           (str(licenses), "third_party_licenses")] + extra_data,
    hiddenimports=extra_imports,
    excludes=["matplotlib", "librosa", "sounddevice", "IPython", "tkinter", "pytest"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="RoomSignal",
          console=True, debug=False, strip=False, upx=False,
          version=str(base / "version_info.txt"), icon=str(base / "room_signal.ico"))
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name="RoomSignal")
