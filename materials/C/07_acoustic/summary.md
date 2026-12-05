English (default) | [简体中文](summary.zh-CN.md)

# First acoustic evidence and subsequent near-distance repeats

Version 2 · 2026-12-04 · Member C

## Conclusion

Actual phone-to-computer OUC reception is established; the first recording has unknown exact distance and is kept separate from measured groups.

## Methods and parameters

The user recorded 15 s of 48 kHz mono PCM16 using a Realtek microphone array, with an iPhone 15 Pro in a dormitory. The first reported distance was no more than 1 m, not a measured 0.3 m. Later instructed 0.3 m recordings form their own group at approximately 50% volume.

## Results

The first 56-bit frame passes CRC and restores OUC, with 0/24 payload errors. Subsequent 0.3 m original/additional batches are 3/3 and 3/3, totaling 6/6 and 0/144 payload errors. All input-overflow flags are false; two additional preambles reach digital full scale and remain included with quality notes.

## Figures and source data

Research figures: Fig05; Fig07; FigS2. The authoritative bilingual files are in ../11_research_release/figures/en and figures/zh-CN. Older image names are compatibility aliases for the corresponding expanded composite figure.

Data files: data/raw/C/1204_C_d03_v1.wav (local only); d03_repeat_summary.json; C_modem/results/field_trials/. Machine values and literal payload strings remain unchanged. Full definitions and statistical caveats are in ../11_research_release/METHODS.md.

## Reproduce

```powershell
.\.venv\Scripts\python.exe -m C_modem.rx --summary
```

Run from the repository root. The command does not open the microphone unless it is specifically the manual recording command. Use the research renderer for the optimized v2 visual output.

## Limitations and course mapping

A successful short packet is not proof of long-message or long-term reliability. The filename of the first recording is not evidence of its distance. A declared example and quality windows are illustrations; full-trial aggregates remain authoritative.

The mapping follows the supplied project execution plan. Actual course-slide page numbers still need verification against the course files. Simulation results are not relabeled as measurements.

## Report contribution

Actual phone-to-computer OUC reception is established; the first recording has unknown exact distance and is kept separate from measured groups.

The user recorded 15 s of 48 kHz mono PCM16 using a Realtek microphone array, with an iPhone 15 Pro in a dormitory. The first reported distance was no more than 1 m, not a measured 0.3 m. Later instructed 0.3 m recordings form their own group at approximately 50% volume. The first 56-bit frame passes CRC and restores OUC, with 0/24 payload errors. Subsequent 0.3 m original/additional batches are 3/3 and 3/3, totaling 6/6 and 0/144 payload errors. All input-overflow flags are false; two additional preambles reach digital full scale and remain included with quality notes.

A successful short packet is not proof of long-message or long-term reliability. The filename of the first recording is not evidence of its distance. A declared example and quality windows are illustrations; full-trial aggregates remain authoritative.
