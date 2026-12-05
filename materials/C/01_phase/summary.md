English (default) | [简体中文](summary.zh-CN.md)

# Two-tone phase-response validation

Version 2 · 2026-12-04 · Member C

## Conclusion

A separate 100/200 Hz two-tone simulation follows signed cosine recovery gain over all 73 phase settings; maximum gain error is about 2.60e-6.

## Methods and parameters

At 48 kHz and a 4 kHz carrier, the weighted two-tone message is coherently recovered with a 500 Hz sixth-order SOS forward-backward low-pass. Phase spans 0–360 degrees in 5-degree steps. The same interval excludes 0.1 s at each edge; gain is projection on the original message and amplitude is the nonnegative RMS ratio.

## Results

Recovery at 0 degrees, suppression near 90 degrees and reversal at 180 degrees are retained. Gain follows cos(phi), whereas RMS ratio follows its absolute value. The full numerical CSV and saved waveforms are preserved.

## Figures and source data

Research figures: FigS1. The authoritative bilingual files are in ../11_research_release/figures/en and figures/zh-CN. Older image names are compatibility aliases for the corresponding expanded composite figure.

Data files: phase_response.csv; phase_summary.json; waveforms.npz; recovery_window.csv. Machine values and literal payload strings remain unchanged. Full definitions and statistical caveats are in ../11_research_release/METHODS.md.

## Reproduce

```powershell
.\.venv\Scripts\python.exe -m C_modem.phase_experiment
```

Run from the repository root. The command does not open the microphone unless it is specifically the manual recording command. Use the research renderer for the optimized v2 visual output.

## Limitations and course mapping

This is deterministic offline simulation, not an acoustic precision estimate. It is distinct from the later 440 Hz plan-aligned example. No uncertainty bars or measured-room claim are added.

The mapping follows the supplied project execution plan. Actual course-slide page numbers still need verification against the course files. Simulation results are not relabeled as measurements.

## Report contribution

A separate 100/200 Hz two-tone simulation follows signed cosine recovery gain over all 73 phase settings; maximum gain error is about 2.60e-6.

At 48 kHz and a 4 kHz carrier, the weighted two-tone message is coherently recovered with a 500 Hz sixth-order SOS forward-backward low-pass. Phase spans 0–360 degrees in 5-degree steps. The same interval excludes 0.1 s at each edge; gain is projection on the original message and amplitude is the nonnegative RMS ratio. Recovery at 0 degrees, suppression near 90 degrees and reversal at 180 degrees are retained. Gain follows cos(phi), whereas RMS ratio follows its absolute value. The full numerical CSV and saved waveforms are preserved.

This is deterministic offline simulation, not an acoustic precision estimate. It is distinct from the later 440 Hz plan-aligned example. No uncertainty bars or measured-room claim are added.
