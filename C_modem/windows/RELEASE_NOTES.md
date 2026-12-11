# Room Signal 5.0.0 — Windows x64

Standalone Windows installer for the whole-project presentation and real browser-microphone receiver. Python and numerical/audio dependencies are included; users do not install Python, Git, npm or pip.

## Assets

- `RoomSignal-5.0.0-windows-x64-Setup.exe`: install and launch from the Start menu.
- `SHA256SUMS.txt`: installer file identity.
- `BUILD_MANIFEST.json`: runtime/dependency versions and exact verification scope.

Windows 10/11 x64, a working Edge/Chrome-class browser and microphone are required. Browser/device drivers are not bundled. Offline after download. The local service binds loopback only; microphone acquisition starts only after a user click and browser permission.

Features: v4's nine presentation sections; Live RX single 4 kHz and dual 4/7 kHz capture; actual text/CRC results; retained WAV/JSON for successes and failures; browser settings and resampling provenance; recordings outside the install directory.

Verified locally: frozen runtime without Python/Conda on PATH; installed application HTTP and archived-audio decoding; install/uninstall with recording preservation; mocked frontend capture lifecycle. An independent clean PC and a new physical over-air trial have not been verified. The installer is not Authenticode-signed; Git SSH Verified is a separate property.

[English usage](https://github.com/liuwenshuo48-cmyk/room-signal-system/blob/main/demo/Room_Signal_Project_v5/README.md) · [中文使用说明](https://github.com/liuwenshuo48-cmyk/room-signal-system/blob/main/demo/Room_Signal_Project_v5/README.zh-CN.md)
