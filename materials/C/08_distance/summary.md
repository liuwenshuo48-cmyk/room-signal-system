English (default) | [简体中文](summary.zh-CN.md)

# Acoustic distance study: all original and additional trials

Version 2 · 2026-12-04 · Member C

## Conclusion

At approximately 50% phone volume, 0.3/1/2 m each have six independent recordings, with 6/4/0 successful OUC frames.

## Methods and parameters

The same phone, dormitory, 4 kHz/50 baud OUC waveform and baseline receiver are used. Each trial is 15 s, mono 48 kHz PCM16. Original three and additional three trials are retained separately. An early unknown-distance recording and generated files are excluded only from the measured-distance grouping, not deleted.

## Results

Original/additional success counts are 3/3+3/3, 1/3+3/3 and 0/3+0/3. Conditional payload error counts are 0/144, 0/120 and 6/48; unavailable recordings are 0, 1 and 4. One 2 m length field is read as 131 instead of 3 bytes, so an incomplete-frame message is not evidence of an early recording stop.

## Figures and source data

Research figures: Fig05a; Fig06; FigS2. The authoritative bilingual files are in ../11_research_release/figures/en and figures/zh-CN. Older image names are compatibility aliases for the corresponding expanded composite figure.

Data files: distance_all_batches_summary.json; distance_results_with_additional.csv; 0_3m_batches.csv; 2m_batches.csv; original distance_baseline_summary.json. Machine values and literal payload strings remain unchanged. Full definitions and statistical caveats are in ../11_research_release/METHODS.md.

## Reproduce

```powershell
.\.venv\Scripts\python.exe -m C_modem.rx --summary
```

Run from the repository root. The command does not open the microphone unless it is specifically the manual recording command. Use the research renderer for the optimized v2 visual output.

## Limitations and course mapping

Six trials per distance are still small sequential samples. The data support near-distance capability and a limitation at the tested 2 m setting, not a universal maximum range or a unique physical cause. Failures are not removed or corrected retrospectively.

The mapping follows the supplied project execution plan. Actual course-slide page numbers still need verification against the course files. Simulation results are not relabeled as measurements.

## Report contribution

At approximately 50% phone volume, 0.3/1/2 m each have six independent recordings, with 6/4/0 successful OUC frames.

The same phone, dormitory, 4 kHz/50 baud OUC waveform and baseline receiver are used. Each trial is 15 s, mono 48 kHz PCM16. Original three and additional three trials are retained separately. An early unknown-distance recording and generated files are excluded only from the measured-distance grouping, not deleted. Original/additional success counts are 3/3+3/3, 1/3+3/3 and 0/3+0/3. Conditional payload error counts are 0/144, 0/120 and 6/48; unavailable recordings are 0, 1 and 4. One 2 m length field is read as 131 instead of 3 bytes, so an incomplete-frame message is not evidence of an early recording stop.

Six trials per distance are still small sequential samples. The data support near-distance capability and a limitation at the tested 2 m setting, not a universal maximum range or a unique physical cause. Failures are not removed or corrected retrospectively.
