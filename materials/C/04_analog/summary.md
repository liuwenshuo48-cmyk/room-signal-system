English (default) | [简体中文](summary.zh-CN.md)

# 440 Hz analog modulation, phase and frequency offset

Version 2 · 2026-12-04 · Member C

## Conclusion

The 440 Hz plan-aligned example produces the predicted translated sidebands, cosine phase gain and 1/5/20 Hz signed beats.

## Methods and parameters

A 0.8-amplitude 440 Hz sine modulates 4 kHz at 48 kHz sampling for 4 s. Recovery uses a factor-two mixer and sixth-order 1,200 Hz SOS forward-backward low-pass. Phase tests use 0/30/60/90 degrees; offset tests use +1/+5/+20 Hz. All errors use the same middle 2 s.

## Results

Two-sided sidebands are ±3560 and ±4440 Hz. Measured phase gains are approximately 0.9999942/0.8660204/0.4999971/0. Signed beat frequencies are exactly the corresponding FFT bins 1/5/20 Hz; recovery NRMSE stays below 5.20e-6. Signed-envelope error stays below 6.59e-6.

## Figures and source data

Research figures: Fig01; Fig02; Fig03. The authoritative bilingual files are in ../11_research_release/figures/en and figures/zh-CN. Older image names are compatibility aliases for the corresponding expanded composite figure.

Data files: analog_summary.json; spectrum_peaks.csv; phase_440.csv; frequency_offset_results.csv; modulation_data.npz; beat_*_hz_data.npz. Machine values and literal payload strings remain unchanged. Full definitions and statistical caveats are in ../11_research_release/METHODS.md.

## Reproduce

```powershell
.\.venv\Scripts\python.exe -m C_modem.analog_experiment
```

Run from the repository root. The command does not open the microphone unless it is specifically the manual recording command. Use the research renderer for the optimized v2 visual output.

## Limitations and course mapping

Offline forward-backward filtering is noncausal. Numerical agreement is not a physical precision claim. Signed gain and nonnegative envelope repetition differ; demonstrating offset does not implement its correction in the actual digital receiver.

The mapping follows the supplied project execution plan. Actual course-slide page numbers still need verification against the course files. Simulation results are not relabeled as measurements.

## Report contribution

The 440 Hz plan-aligned example produces the predicted translated sidebands, cosine phase gain and 1/5/20 Hz signed beats.

A 0.8-amplitude 440 Hz sine modulates 4 kHz at 48 kHz sampling for 4 s. Recovery uses a factor-two mixer and sixth-order 1,200 Hz SOS forward-backward low-pass. Phase tests use 0/30/60/90 degrees; offset tests use +1/+5/+20 Hz. All errors use the same middle 2 s. Two-sided sidebands are ±3560 and ±4440 Hz. Measured phase gains are approximately 0.9999942/0.8660204/0.4999971/0. Signed beat frequencies are exactly the corresponding FFT bins 1/5/20 Hz; recovery NRMSE stays below 5.20e-6. Signed-envelope error stays below 6.59e-6.

Offline forward-backward filtering is noncausal. Numerical agreement is not a physical precision claim. Signed gain and nonnegative envelope repetition differ; demonstrating offset does not implement its correction in the actual digital receiver.
