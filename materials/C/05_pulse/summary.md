English (default) | [简体中文](summary.zh-CN.md)

# Rectangular and Hann-smoothed BPSK spectra

Version 2 · 2026-12-04 · Member C

## Conclusion

For the same 512 bits, one-symbol Hann smoothing reduces the normalized out-of-band fraction by 47.31 dB while retaining the tested noiseless decisions.

## Methods and parameters

At 48 kHz/4 kHz/50 baud, a unit-sum 961-sample symmetric Hann kernel smooths rectangular baseband using edge extension and centered alignment. Both Welch spectra use 1 s Hann analysis windows, 50% overlap, no detrending and individual unit-total-power normalization. All 24,001 frequency bins enter metrics.

## Results

Outside the predeclared ±150 Hz band, fractions are 3.37452% and 0.0000626794%. Symmetric 99% power widths are 1032 and 76 Hz; the corresponding radii are 516 and 38 Hz. Main 512-bit errors are zero in both branches; 32 compatibility cases at two carriers/four rates/four sequences also have zero errors.

## Figures and source data

Research figures: Fig04. The authoritative bilingual files are in ../11_research_release/figures/en and figures/zh-CN. Older image names are compatibility aliases for the corresponding expanded composite figure.

Data files: pulse_summary.json; psd_all_frequencies.csv; source_bits.npy; baseband_data.npz; *_passband.npz; demodulation_checks.csv. Machine values and literal payload strings remain unchanged. Full definitions and statistical caveats are in ../11_research_release/METHODS.md.

## Reproduce

```powershell
.\.venv\Scripts\python.exe -m C_modem.pulse_experiment
```

Run from the repository root. The command does not open the microphone unless it is specifically the manual recording command. Use the research renderer for the optimized v2 visual output.

## Limitations and course mapping

One fixed-seed sequence is a descriptive comparison, not a multi-seed confidence estimate. Average signal power and delay treatment change; no noisy-room BER benefit is established. This local experiment does not replace the official rectangular transmitter.

The mapping follows the supplied project execution plan. Actual course-slide page numbers still need verification against the course files. Simulation results are not relabeled as measurements.

## Report contribution

For the same 512 bits, one-symbol Hann smoothing reduces the normalized out-of-band fraction by 47.31 dB while retaining the tested noiseless decisions.

At 48 kHz/4 kHz/50 baud, a unit-sum 961-sample symmetric Hann kernel smooths rectangular baseband using edge extension and centered alignment. Both Welch spectra use 1 s Hann analysis windows, 50% overlap, no detrending and individual unit-total-power normalization. All 24,001 frequency bins enter metrics. Outside the predeclared ±150 Hz band, fractions are 3.37452% and 0.0000626794%. Symmetric 99% power widths are 1032 and 76 Hz; the corresponding radii are 516 and 38 Hz. Main 512-bit errors are zero in both branches; 32 compatibility cases at two carriers/four rates/four sequences also have zero errors.

One fixed-seed sequence is a descriptive comparison, not a multi-seed confidence estimate. Average signal power and delay treatment change; no noisy-room BER benefit is established. This local experiment does not replace the official rectangular transmitter.
