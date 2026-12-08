# C delivery — 8 December 2026

[中文](README.zh-CN.md)

## Start here

Open [`../15_html_demo/Room_Signal_Demo.html`](../15_html_demo/Room_Signal_Demo.html) in a browser. The standalone file includes all 42 computed examples and defaults to English. Switch to Chinese at the top right. It is a result viewer, not a live Python simulator. No server or internet access is needed.

For the native window, double-click `C_modem/Start_Demo.cmd` from the repository root. For reproducible calculations and screen-recording instructions, see [`C_modem/DEMO_GUIDE.md`](../../../C_modem/DEMO_GUIDE.md) and [`C_modem/JOINT_INTEGRATION.md`](../../../C_modem/JOINT_INTEGRATION.md).

## Files and purpose

| Location | Contents |
|---|---|
| `C_modem/joint_integration.py` | C packets, D1 public mixing/filtering and receiver, D2 channel/noise/equalizer integration |
| `materials/C/12_joint_integration/` | Six measured IRs plus unit control; 196 channel evaluations; full failures, conditional BER and paired summary |
| `C_modem/joint_demo.py` and `materials/C/13_joint_demo/` | One classroom example and terminal demonstration |
| `C_modem/demo_app.py` and `materials/C/14_demo_app/` | Native bilingual dashboard, selected exports, 42-case calculation check |
| `C_modem/build_demo_html.py`, `C_modem/demo_viewer.html`, `materials/C/15_html_demo/` | Standalone HTML builder, source template, generated viewer and build provenance |
| `materials/C/16_delivery_20261208/` | Delivery index and machine-readable verification |

The four files directly inside `14_demo_app/` are the original classroom-1/no-noise export and scenario check. Case-named subdirectories are later exports, not additional independent measurements. Data literals, CSV fields and JSON schemas remain English; explanatory documents and charts have English/Chinese counterparts.

## Results and limits

For six measured room IRs, both packets passed CRC in 1/6 clean, 3/18 at 30 dB and 3/18 at 15 dB raw cases. Known-IR equalization yielded 6/6, 18/18 and 18/18 respectively; all 2,688 comparable equalized payload bits were recovered in this batch. These paired packet trials reuse OUC/HELLO, the IRs and fixed seeds. They are not a long-sequence BER or population reliability study. The 42 HTML scenarios extend the noise range down to -30 dB and include failures after equalization.

All comparisons are offline. The equalizer knows the exact IR. SNR is defined over the full padded received waveform including silence and tails. Acquisition failures have unavailable BER, not zero errors. Known IRs contain the measurement-device response and NPY assumes 48 kHz. No new microphone recordings or backup video were produced by these programs.

## Handoff status

Local calculations and software checks are complete as recorded in `verification.json`. This does not certify teammate review, M acceptance, S receipt, browser visual review or video recording. The HTML browser preview was blocked by local-access restrictions; its JavaScript and all 42 cases in two languages were checked with a synthetic DOM. Native-window display and export were tested. Teammates should check conclusions and parameters before formal handoff.

A's external six-IR package is reused locally, not copied into this delivery. The default Python example uses D2's packaged classroom IR. The built HTML embeds all computed results and needs neither A's ZIP nor the Python environment for viewing.
