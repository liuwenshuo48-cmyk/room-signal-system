# C / D1 / D2 offline integration

[中文](JOINT_INTEGRATION.zh-CN.md)

Run in the repository root with the existing project environment:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m C_modem.joint_integration --output-dir "materials/C/12_joint_integration_packaged"
```

This uses the classroom IR already included by D2 and a unit-channel control. To reproduce the full six-IR run, extract A's `A_Role_FINAL_v3_COMPLETE_2026-12-04.zip` locally and pass the extracted directory:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m C_modem.joint_integration --ir-dir "E:\信号与系统\work\A_role_review_20261204_v3\A_Role_Final_Submission"
```

All IRs must be the verified 48 kHz real impulse responses; NPY files do not encode sample rate. Verify the six input hashes against `materials/C/12_joint_integration/results.json`. The optional six-IR input is not duplicated in this C delivery.

The script reuses C's packet generation, D1's public mixing/filtering and robust packet receiver, and D2's public convolution, noise and equalizer. D1's `bw` is full bandwidth: 2300 Hz for acquisition and 250 Hz for data. It asserts agreement with D1's original receiver for both clean unit-channel packets. No member's core implementation is modified.

The full run contains seven channels (unit plus six measured IRs), three SNR conditions, one noiseless or three noisy repetitions, two methods and two carriers: **196 per-channel evaluations**. Fixed messages and fixed noise seeds permit paired comparison; these are not independent room measurements. Both methods receive the identical noisy waveform. No extra phase, delay or packet-position information is passed to the receiver. The equalizer alone receives the known IR. The public channel function truncates to input length, so the transmitter is explicitly padded to retain the convolution tail. Noise SNR is defined over this whole padded waveform, including silence.

`trials.csv` retains failures and leaves BER unavailable when acquisition or a complete known payload is unavailable. A CRC-pass fraction on these short deterministic packets is not a long-run BER estimate. `summary.md` / `summary.zh-CN.md` report paired outcomes; `results.json` records parameters and IR hashes. Existing output filenames are replaced on rerun; use a new `--output-dir` to preserve another run.

This supplies an offline integration result for team review. It does not replace dual-channel over-air testing, unknown-IR equalizer validation, teammate review or M's acceptance. D2's guarded-symbol method is not silently applied to the existing unguarded packet format.
