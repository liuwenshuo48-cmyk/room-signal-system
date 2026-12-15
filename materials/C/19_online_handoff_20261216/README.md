# C handoff for the 16 December online review

[中文](README.zh-CN.md)

Prepared and redecoded 2026-12-13. This is preparation, not a claim that the 16 December meeting or M's acceptance has occurred.

## Single-link records for M / D2

| Recording | Distance | Approximate slider volume | Text | CRC | Payload BER |
|---|---:|---:|---|---|---|
| `data/raw/C/1204_C_d03_v2.wav` | 0.3 m | 50% | OUC | Passed | 0/24 = 0 |
| `data/raw/C/1204_C_d20_v1.wav` | 2 m | 50% | No decoded text | Not reached: no synchronization | **Missing** |

Dormitory, iPhone 15 Pro; 48 kHz mono, 4 kHz carrier, 50 baud. Conditions are taken from the archive, not newly measured. The full 25-recording manifest remains at `data/raw/C/recordings_manifest.csv`.

Receiver: `C_modem.rx` / `C_modem.sync.receive_packet` / `common.modem`, code snapshot `91d27f207512da33f534622ea97560db4c43cb23`; relevant core files match the fetched remote. Source and input hashes are in `review_evidence.json`. The correlation threshold is 0.35: observed scores are 0.762183 and 0.308623. Missing acquisition is not a CRC pass or zero payload error.

[single_link_records.csv](single_link_records.csv) keeps missing BER empty with an explicit missing flag; the [Chinese table](single_link_records.zh-CN.csv) spells out 缺测.

## Program and transmit files

- [Windows v5 download](https://github.com/liuwenshuo48-cmyk/room-signal-system/releases/tag/v5.0.0-windows).
- [Live RX operation](../../../demo/Room_Signal_Project_v5/README.md).
- [Single OUC WAV](../../../demo/Room_Signal_Project_v5/assets/phone_tx_single.wav).
- [Dual OUC / HELLO WAV](../../../demo/Room_Signal_Project_v5/assets/phone_tx_dual.wav). Both are also downloadable in Live RX.
- Standalone single receiver: `C_modem/rx.py`; browser backend: `C_modem/live_demo_server.py`.

The Chinese companion supplies archive-recheck commands. No microphone is needed for rechecking. The failed 2 m command is expected to exit 1. This preparation used a separate log directory and did not alter frozen trial statistics.

## Dual-link display

D1's `materials/D1/01_双路频分复用_v3/field/trial2.wav` was redecoded: 4 kHz → OUC and 7 kHz → HELLO, both CRCs passed, matching the archived JSON. The figure represents one archived recording, not a new online measurement or a reliability estimate. English/Chinese PNG/PDF/SVG files are supplied.

The updated display contains the transmission/reception schematic, actual per-channel results (preamble scores and payload lengths), and interpretation of frequency division, success criteria and the scope of the conclusion. Schematic arrows describe the method; no simulated waveform is presented as measured data.

- English: [PNG](D1_dual_recording_review.en.png), [PDF](D1_dual_recording_review.en.pdf), [SVG](D1_dual_recording_review.en.svg).
- Chinese: [PNG](D1_dual_recording_review.zh-CN.png), [PDF](D1_dual_recording_review.zh-CN.pdf), [SVG](D1_dual_recording_review.zh-CN.svg).
- Format: 16:9 presentation canvas, 4800 × 2700 PNG at 300 dpi; minimum text size 14 pt.

## Remote review update — 15 December

Checked the remote main branch at `6b7062a74d1adb9b64583a0444b04efc9762b603`. [D1's handoff](../../D1/02_online_handoff_20261216/README.zh-CN.md) explicitly confirms the text, CRC results, preamble scores and payload lengths in this Chinese display. Its image has the same Git blob ID as C's Chinese PNG: `23da7ee8393bdc6bc35d197f190dd76ba2cf5fee`. D1's display review is therefore confirmed; this does not claim M's registration or D2's final comparison is complete.

The receiver modules and C's original WAVs are unchanged against that remote revision. The earlier `91d27f2` receiver snapshot and 13 December recheck date remain preserved as provenance. [Recheck logs](recheck_logs/summary.json) contain the two original review outputs and summary, without changing frozen field-trial statistics.

With v5 running, [Review_Archives.cmd](../../../C_modem/Review_Archives.cmd) replays the two C and two D1 archived WAVs through the local receiver, without Python installation or microphone capture. Run it from the complete repository checkout, not a single downloaded script. If v5 uses a different port, pass `-BaseUrl http://127.0.0.1:PORT`. Outputs are written to `REVIEW_OUTPUT/` and v5's capture directory. This is archive replay, not a new over-air measurement; the table above remains the payload-BER reference. The script was tested with the bundled v5 receiver and all four expected outcomes matched. The .cmd changes execution policy only for its PowerShell process.

The large offline ZIP and installer are not source-repository entries; the published [v5 installer](https://github.com/liuwenshuo48-cmyk/room-signal-system/releases/tag/v5.0.0-windows) remains the runtime download. No existing Release is changed by this handoff update.
