# Room Signal v5: installation and use

[中文](README.zh-CN.md)

v5 retains the nine whole-project presentation sections and adds Live RX: the computer browser captures microphone audio and the local receiver decodes phone playback. The Windows installer includes Python and numerical/audio dependencies; a new computer needs no Python, Git, npm or pip installation.

## 1. Download the Windows installer from GitHub

1. Open the [repository Releases](https://github.com/liuwenshuo48-cmyk/room-signal-system/releases).
2. Select `Room Signal 5.0.0 — Windows x64` and download `RoomSignal-5.0.0-windows-x64-Setup.exe` from Assets.
3. Run it, select language and destination, and launch Room Signal from the Start menu or installation-finish checkbox.
4. The app opens the local browser page. Keep its console running; closing it stops reception. Port 8767 is used when available, otherwise an available port is selected automatically.

Target: Windows 10/11 x64 with a working Edge/Chrome-class browser and microphone. Browser and device drivers are not bundled. After download, operation is offline. If this version is absent from Releases it has not been published; the Code download is source, not the standalone installer.

The installer defaults to `E:\信号与系统\RoomSignal` when E: exists, otherwise the current user's Programs directory. Destination is selectable. It installs for the current user, without a system service or automatic startup.

## 2. Phone-to-microphone reception

1. English is default; switch to Chinese at the top right if needed, then open Live RX.
2. Download the single/dual phone WAV and transfer it to the phone. Single sends OUC at 4 kHz; dual sends OUC/HELLO at 4/7 kHz.
3. Select matching receiver mode and computer microphone. Room, distance, phone and volume are optional reported metadata, not inferred measurements.
4. Click Record 15 seconds and grant browser permission. After sample counting starts, leave about 3 seconds of room noise, play the WAV once on the phone, then retain noise at the end.
5. Capture stops and decodes after 15 seconds. Stop & decode can finish earlier after at least one second of samples. The right panel shows actual text, CRC/failure, detection score and amplitude quality.
6. Download the trial WAV/JSON if needed. Failed outcomes remain saved; historical recordings/statistics are not modified.

Expected text is not supplied to the decoder. The page never automatically captures or monitors the microphone. Actual browser settings/rate are recorded. Python resamples to 48 kHz as necessary, saves PCM16 without peak normalization and reports clipping. A CRC pass alone cannot independently verify a physical speaker-to-microphone path.

## 3. Recordings and exit

- The capture directory is displayed in Live RX and the application console. Installed builds default to `E:\信号与系统\outputs\C_live_demo` when E: exists, otherwise the user's `Documents\RoomSignal\recordings`.
- Unique WAV/JSON names retain UTC time, device settings and actual receiver output.
- Leaving Live RX cancels an unfinished capture and releases the device. Language switching preserves active capture. Aborted partial buffers are not submitted.
- Closing the page stops media tracks; closing the application console stops the local service.
- Uninstall does not intentionally delete the separate recording directory.

## 4. Presentation sections

Overview, Measure, Reverb, Principles, Dual link, Over-air, BER, Mitigation and Conclusions retain v4 data. Schematic/model playback and archived acoustic audio remain distinct from newly captured audio. All playback is manual.

## 5. Source checkout with an existing environment

Get the current [GitHub repository](https://github.com/liuwenshuo48-cmyk/room-signal-system). From its root run:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m C_modem.live_demo_server
```

Or use `demo/Room_Signal_Project_v5/Start_Live_Demo.cmd`. Source operation needs project dependencies. Downloading HTML alone does not supply the backend. Opening index.html directly shows archived sections; Live RX requires the app's local HTTP URL.

## 6. Troubleshooting

| Symptom | Action |
|---|---|
| No installer found | Look in Release Assets; repository source does not include the large runtime |
| Receiver disconnected | Launch Room Signal and use its local page; source users use Start_Live_Demo.cmd |
| Microphone denied | Check browser site permissions and retry through a user click |
| Missing device labels | Refresh after initial permission; browsers may hide names beforehand |
| Preamble/CRC failure | Check one phone playback, correct mode and microphone; the failed file remains saved |
| Samples do not accumulate | Check input and AudioWorklet support; timeout processes the available buffer |
| Different port appears | The default was occupied; use the URL actually opened |
| Windows blocks installation | This build has no Windows application signature; follow the machine's review policy without disabling protection |

The service binds only loopback, not LAN; it checks Host/Origin and a session token and sends no capture to an external service. The installer is not Authenticode-signed. SSH Verified on a Git commit is not a Windows application signature.

## 7. Verification scope

Source API tests cover transmit WAVs, archived single success/failure, dual reception, 44.1 kHz conversion, saved files, access control and invalid input. Frontend tests mock microphone interfaces for permission, stop/release, cancellation and escaped text. They do not establish a new physical over-air success. Installer tests and independent fresh-PC status are recorded in the Release BUILD_MANIFEST.json.

## Recorded operation example

[Phone-to-computer video and review](../videos/README.md): a user-supplied clip shows new single-link OUC and dual-link OUC / HELLO results with CRC passed. The MP4 is stored in the repository under `demo/videos/`; it is distinct from archived model playback.
