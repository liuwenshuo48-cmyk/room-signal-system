English (default) | [简体中文](summary.zh-CN.md)

# Automatic packet acquisition and fixed phase correction

Version 2 · 2026-12-04 · Member C

## Conclusion

All 90 predeclared synthetic synchronization cases recovered the exact text; all seven invalid-recording categories were rejected.

## Methods and parameters

Two carriers, three sample delays (0, 1, 6577), five phases (0/45/90/180/270 degrees) and three noise settings (none/0/10 dB) form the grid. Gain is seeded in 0.1–0.8. A complex chirp correlation locates the packet; the known sync signs estimate constant phase. The receiver never receives the true impairment parameters.

## Results

Maximum start error in this grid was zero samples; maximum phase error was approximately 0.817 degrees. The default noisy PCM16 example estimates 72.888 degrees from a synthetic 73-degree offset and restores the message. Silence, noise-only, short/preamble-only, truncated, bad-payload and bad-sync inputs remain explicit failures.

## Figures and source data

Research figures: Methods; actual acquisition example in Fig07. The authoritative bilingual files are in ../11_research_release/figures/en and figures/zh-CN. Older image names are compatibility aliases for the corresponding expanded composite figure.

Data files: sync_cases.csv; sync_checks.json; sync_demo_result.json; transmit_with_preamble.wav; simulated_recording.wav. Machine values and literal payload strings remain unchanged. Full definitions and statistical caveats are in ../11_research_release/METHODS.md.

## Reproduce

```powershell
.\.venv\Scripts\python.exe -m C_modem.sync_demo
```

Run from the repository root. The command does not open the microphone unless it is specifically the manual recording command. Use the research renderer for the optimized v2 visual output.

## Limitations and course mapping

This is a fixed-phase, single-candidate receiver. It does not track persistent frequency/clock drift or search continuous frames. The synthetic noise/channel check does not replace D2 room-response evaluation; seven negatives do not estimate a general false-alarm rate.

The mapping follows the supplied project execution plan. Actual course-slide page numbers still need verification against the course files. Simulation results are not relabeled as measurements.

## Report contribution

All 90 predeclared synthetic synchronization cases recovered the exact text; all seven invalid-recording categories were rejected.

Two carriers, three sample delays (0, 1, 6577), five phases (0/45/90/180/270 degrees) and three noise settings (none/0/10 dB) form the grid. Gain is seeded in 0.1–0.8. A complex chirp correlation locates the packet; the known sync signs estimate constant phase. The receiver never receives the true impairment parameters. Maximum start error in this grid was zero samples; maximum phase error was approximately 0.817 degrees. The default noisy PCM16 example estimates 72.888 degrees from a synthetic 73-degree offset and restores the message. Silence, noise-only, short/preamble-only, truncated, bad-payload and bad-sync inputs remain explicit failures.

This is a fixed-phase, single-candidate receiver. It does not track persistent frequency/clock drift or search continuous frames. The synthetic noise/channel check does not replace D2 room-response evaluation; seven negatives do not estimate a general false-alarm rate.
