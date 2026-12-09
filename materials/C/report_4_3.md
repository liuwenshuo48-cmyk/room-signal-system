# 4.3 Acoustic text communication and synchronization

[中文](report_4_3.zh-CN.md)

2026-12-09; member C, report contribution v1. The Report text can be inserted into Section 4.3. Supporting parameters, figures and sources follow separately; M assigns final report-wide figure numbers.

## Report text

To examine coherent-demodulation requirements and transmit text acoustically, a 440 Hz sinusoid of numerical amplitude 0.8 was modulated onto a 4 kHz carrier at a 48 kHz mono sampling rate. Phase offsets of 0°, 30°, 60° and 90° produced recovery gains of approximately 1, 0.866, 0.5 and 0, consistent with cos φ. Carrier offsets of 1, 5 and 20 Hz produced the corresponding beat frequencies. Rectangular and smoothed pulse spectra were also compared to characterize out-of-band energy.

The digital link used UTF-8 and 50-baud BPSK, with a preamble, silent interval, synchronization word, length field and CRC-8. Correlation located the preamble; the synchronization word estimated phase before coherent integration and bit decisions. An aligned PCM16 internal round trip recovered a 30-byte mixed Chinese/English payload without errors. Phone playback and computer recording also recovered OUC over air.

In dormitory recordings at approximately 50% phone volume, six trials at each of 0.3, 1 and 2 m yielded 6, 4 and 0 CRC passes. At 1 m, the approximately 30%, 50% and 70% settings yielded 3/3, 4/6 and 3/3 passes. Every failed trial was retained.

Frame success and conditional payload BER were reported separately. BER was unavailable when synchronization failed or the known reference-payload window was incomplete. The evidence supports short-range short-text transmission, not long-distance or long-sequence reliability. Slider volume was not calibrated sound pressure; environmental variation, device gain and clock offsets remain possible influences. The receiver corrects a constant phase within one frame without continuous frequency-offset tracking. The small repeated batches do not establish an optimal volume or universal range.

The Chinese counterpart has a 300–500-character main text; supporting material below is outside that count.

## One-sentence finding

At approximately 50% phone volume in the dormitory, six over-air trials at each of 0.3 / 1 / 2 m yielded 6 / 4 / 0 CRC passes; the 0.3 m trials satisfy the plan's short-range text-transmission acceptance goal.

## Parameters

| Item | Setting |
|---|---|
| Sampling / capture | 48 kHz mono; 15 s PCM16 WAV recordings |
| Analog modulation | 440 Hz sinusoid, numerical amplitude 0.8; 4 kHz carrier; 4 s duration |
| Analog demodulation | Factor-two mixing; sixth-order Butterworth SOS forward-backward low-pass at 1,200 Hz; exclude 1 s at each edge |
| Phase / carrier offset | 0°, 30°, 60°, 90°; local-oscillator offsets +1, +5, +20 Hz |
| BPSK | 4 kHz, 50 baud, 960 samples/symbol; bits mapped to ±1 |
| Frame | 0.3 s chirp + 0.1 s silence + 16-bit sync + 8-bit byte length + UTF-8 payload + CRC-8 |
| CRC | Polynomial 0x07, init 0, no reflection, xorout 0; covers length byte and payload |
| Receiver | Normalized preamble-correlation threshold 0.35; sync-word constant-phase estimate; coherent integration, length and CRC checks |
| Internal sentence evidence | `你好，房间！Hello, room!`, 30 bytes / 272 frame bits; aligned PCM16 round trip with no errors |
| Acoustic payload | OUC, 3 bytes / 24 payload bits / 56 frame bits; expected text is not used for decisions |
| Hardware / environment | iPhone 15 Pro playback; Realtek(R) Audio microphone array; dormitory |
| Distance / volume | 0.3, 1, 2 m; approximately 30%, 50%, 70% slider volume, without SPL calibration |
| Capture-date basis | Recording batch identifier `1204_C`; capture sidecars do not separately record exact wall-clock time; contribution compiled 2026-12-09 |
| Pulse comparison | Fixed 512 bits at 50 baud; symmetric 961-sample Hann kernel, about 20 ms; offline spectra and noiseless compatibility only |

## Over-air results

| Distance at approximately 50% volume | Trials | CRC passes | Comparable payload errors/bits | BER-unavailable trials |
|---|---:|---:|---:|---:|
| 0.3 m | 6 | 6 | 0/144 | 0 |
| 1 m | 6 | 4 | 0/120 | 1 |
| 2 m | 6 | 0 | 6/48 | 4 |

| Approximate slider volume at 1 m | Trials | CRC passes |
|---|---:|---:|
| 30% | 3 | 3 |
| 50% | 6 | 4 |
| 70% | 3 | 3 |

The six 1 m / 50% trials appear in both comparisons and must not be counted twice. There are 24 known-condition recordings; one earlier uncertain-distance recording is retained but excluded from measured-distance groups. A CRC or length error does not automatically make conditional payload BER unavailable if synchronization is valid and the known reference window is complete. The 2 m ratio 6/48 covers only comparable payloads, not all failed trials.

## Figure files

| Working ID | Subject | Paper-size files | Caption points |
|---|---|---|---|
| C-1 | Time and frequency views of modulation | [PDF](11_research_release/figures/en/paper/Fig01_modulation.pdf) / [SVG](11_research_release/figures/en/paper/Fig01_modulation.svg) / [PNG](11_research_release/figures/en/paper/Fig01_modulation.png) | Deterministic 440 Hz / 4 kHz simulation; sidebands appear around the carrier. |
| C-2 | Phase mismatch and recovery gain | [PDF](11_research_release/figures/en/paper/Fig02_phase.pdf) / [SVG](11_research_release/figures/en/paper/Fig02_phase.svg) / [PNG](11_research_release/figures/en/paper/Fig02_phase.png) | Analog recovery at 0°, 30°, 60° and 90° compared with cos φ. |
| C-3 | Carrier offset and beats | [PDF](11_research_release/figures/en/paper/Fig03_frequency_offset.pdf) / [SVG](11_research_release/figures/en/paper/Fig03_frequency_offset.svg) / [PNG](11_research_release/figures/en/paper/Fig03_frequency_offset.png) | Offsets of +1, +5 and +20 Hz produce signed beats; this is not a frequency-tracking result. |
| C-4 | Rectangular versus smoothed pulse spectra | [PDF](11_research_release/figures/en/paper/Fig04_pulse_shaping.pdf) / [SVG](11_research_release/figures/en/paper/Fig04_pulse_shaping.svg) / [PNG](11_research_release/figures/en/paper/Fig04_pulse_shaping.png) | Fixed bit sequence; PSDs are individually unit-power normalized, without an acoustic BER-improvement claim. |
| C-5 | Frame success by distance and volume | [PDF](11_research_release/figures/en/paper/Fig05_acoustic_performance.pdf) / [SVG](11_research_release/figures/en/paper/Fig05_acoustic_performance.svg) / [PNG](11_research_release/figures/en/paper/Fig05_acoustic_performance.png) | All original/additional trials retained; nominal 95% exact binomial intervals, with small sequential samples. |

Corresponding presentation-size PDF/SVG/300 dpi PNG files use the same stems under `11_research_release/figures/en/presentation/`. Paper and presentation versions have different physical sizes and type sizes. Working IDs do not replace M's final numbering.

## Course mapping

Transcribed from Appendix A of the project execution plan v1, dated 2026-11-30. **These are the plan's page references, not a completed check against the original lecture files.**

| Topic | Location specified by the plan |
|---|---|
| DSB-SC and spectral translation | Chapter 4, pp. 15–19; Chapter 3, p. 78 |
| Synchronization and phase | Chapter 4, pp. 18, 28 |
| Amplitude / phase distortion | Chapter 4, pp. 47–50 |
| Sampling and recording | Sampling, pp. 10–12 |

## Limits and sources

The analog tests are noiseless and use offline forward-backward filtering. Numerical agreement is not acoustic measurement precision. The internal sentence test assumes aligned framing and does not substitute for over-air acquisition. Short messages and small sequential batches do not establish arbitrary long-message performance, maximum range or optimal volume. Preamble full-scale events and other quality limitations remain in the original evidence.

- Analog phase/offset: [phase_440.csv](04_analog/phase_440.csv), [frequency_offset_results.csv](04_analog/frequency_offset_results.csv).
- Sentence round trip: [demo_result.json](02_text_loopback/demo_result.json).
- Pulse spectra: [pulse_summary.json](05_pulse/pulse_summary.json).
- All-batch [distance](08_distance/distance_results_with_additional.csv) and [volume](09_volume/volume_results_with_additional.csv) tables.
- Capture conditions: [recordings_manifest.csv](../../data/raw/C/recordings_manifest.csv); per-trial receiver records under `C_modem/results/field_trials/`.
- Joint verification: `materials/C/12_joint_integration/`; whole-project viewer: `demo/Room_Signal_Project_v4/`. Known-IR simulation is not relabeled as dormitory over-air evidence.

The older research report is preserved. This contribution does not modify root README, acceptance flags or teammate-review records.
