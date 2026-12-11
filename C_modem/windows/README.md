# Windows installer build

[中文](README.zh-CN.md)

End-user installation and microphone operation are documented in [v5 README](../../demo/Room_Signal_Project_v5/README.md). The installer, not a source download, supplies the Python runtime.

## Build inputs

- Windows x64 and CPython 3.13; the release build used official CPython 3.13.2.
- A separate environment with `requirements-build.txt`.
- [PyInstaller](https://pyinstaller.org/en/stable/) 6.22.3 and [Inno Setup](https://jrsoftware.org/inno-setup/downloads) 6.7.4.
- The repository's v4 page and v5 source/assets. The builder first regenerates v5.

From the repository root, with a new build environment:

```powershell
python -m venv "E:\信号与系统\work\windows_v5_build\build_env"
& "E:\信号与系统\work\windows_v5_build\build_env\Scripts\python.exe" -m pip install --cache-dir "E:\信号与系统\cache\pip" -r C_modem/windows/requirements-build.txt
& "E:\信号与系统\work\windows_v5_build\build_env\Scripts\python.exe" C_modem/windows/build_windows.py --iscc "E:\信号与系统\tools\inno_setup\compiler\ISCC.exe"
```

Work and output paths stay under the repository's parent. Defaults are `work/windows_v5_build/` and `outputs/windows_v5/`. The build writes no runtime, installer, environment or test capture into Git-tracked directories. The spec includes only the v5 site, decoder dependencies, bundled runtime and third-party licenses; it excludes plotting/recording libraries unnecessary for browser input.

## Checks and publishing

The executable self-test decodes bundled single/dual transmit WAVs without microphone or browser. Installed-process smoke tests use only Windows System32 on PATH, with Python/Conda variables removed and a working directory outside the checkout. These checks do not replace an independent new-PC or physical-microphone trial. Installer output is not Authenticode-signed.

The setup EXE is larger than the repository's 10 MB limit. It belongs in GitHub Release Assets, not the source tree. `SHA256SUMS.txt` identifies the installer, and `BUILD_MANIFEST.json` records versions and test scope. Source commits retain the user's SSH signing configuration. Publishing requires the user's final confirmation; this builder performs no Git commit, push or release upload.

The installer is per-user, offers English/Chinese, creates Start menu/optional desktop shortcuts and includes uninstall support. Captures are stored outside the application directory and are not intentionally deleted on uninstall. No startup task, system service, firewall exception or browser is installed.

The bundled Rough.js license remains with its assets. Python and package license files are collected into `third_party_licenses` during the build. The Simplified Chinese installer translation is the original [Inno Setup official translation](https://jrsoftware.org/inno-setup/translations), kept in `ChineseSimplified.isl` with author comments intact.
