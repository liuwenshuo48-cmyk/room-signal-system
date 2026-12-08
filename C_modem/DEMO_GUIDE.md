# Equalization demo operation

[中文](DEMO_GUIDE.zh-CN.md)

## Window application (recommended)

Double-click `C_modem/Start_Demo.cmd`, or run:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m C_modem.demo_app
```

Click **Run demo**. The window shows fixed experiment parameters, decoded text and receiver status before/after equalization, plus three signal-envelope plots. Switch **English / 中文** at the top right without rerunning. **Export results & bilingual charts** saves the JSON and English/Chinese signal charts under `materials/C/14_demo_app/`, replacing the same output names. The plots are 2 ms min/max envelopes, with independent vertical scales in arbitrary units, not measured sound pressure. For a recording, capture the window and explain the parameter and result rows; the plots show waveform structure, not a BER curve.

Choose a channel and a waveform SNR, then click Run demo. This computer offers the unit control, three classroom IRs and three corridor IRs. Six noise settings (no added noise, 30, 15, 0, -15, -30 dB) give 42 combinations. Changing a selection clears stale results. English/Chinese switching preserves the selection. Exports are now separated by channel and noise setting, so different examples do not overwrite each other. A repeated export of the same case replaces that case's files.

Recommended sequence: unit/no noise → classroom 1/no noise → corridor 1/15 dB → classroom 1/-30 dB. The last example shows that known-IR equalization does not guarantee recovery under sufficiently strong noise. Noise is applied to the received dual-packet waveform, with power averaged over the entire padded waveform, including silence and convolution tails. This is not Eb/N0 or D2's active-window SNR. The seed is fixed for repeatability; each case is one short-message realization, not a statistical BER curve. Individual packet outcomes need not change monotonically with noise.

The six IRs are reused from A's existing extraction under the project parent. On a different machine only the packaged classroom IR and unit control may be available; use `--ir-dir` to select the extracted A package. No IRs are downloaded or duplicated. Known hashes are checked against the existing integration manifest when present. All inputs must have 48 kHz sample rate, which NPY files themselves do not encode.

The application uses the existing environment and performs no microphone recording, playback or upload. No installation is required on this configured computer. To start in Chinese, append `--lang zh-CN` to the command.

## Terminal application

Open PowerShell in `E:\信号与系统\room-signal-system`. No new recording or installation is required.

```powershell
cd "E:\信号与系统\room-signal-system"
.\.venv\Scripts\python.exe -X utf8 -m C_modem.joint_demo --step
```

Wait for the parameter header. Press Enter once to display the unequalized result. The 4 kHz channel recovers OUC; the 7 kHz channel fails the synchronization-word check. Press Enter again to display the equalized result: both OUC and HELLO pass CRC. The final lines compare both outcomes. To use Chinese, add `--lang zh-CN`; omit `--step` to display everything without pauses.

For a backup video, first rehearse the command. Enlarge the PowerShell font, clear unrelated output with `Clear-Host`, and start your existing screen recorder before running the command. Record the parameter header and both Enter-controlled stages, about 45–60 seconds. If the Windows Game Bar is available, Win+Alt+R toggles recording of the active supported application; its default save location is Videos/Captures. Move the final clip to `E:\信号与系统\outputs\C_demo\` using File Explorer. No recording is started by this script.

Suggested narration: “This is an offline simulation using a measured classroom impulse response, not live acoustic transmission. Two messages share the channel on 4 and 7 kHz carriers. Before equalization the second channel fails synchronization. We apply a regularized equalizer using the known impulse response to the same received waveform. Both messages now pass CRC. This short-message example illustrates the principle; it does not prove real-world reliability.”

The script recomputes results on every run. `materials/C/13_joint_demo/` contains `demo_result.json` and paired English/Chinese summaries. The selected IR hash is verified before use. These files are replaced on rerun; use `--output-dir` for a separate copy. Full multi-IR evaluation remains in `materials/C/12_joint_integration/`. No files are committed or pushed automatically.
