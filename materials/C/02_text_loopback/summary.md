English (default) | [简体中文](summary.zh-CN.md)

# UTF-8 framing and PCM16 text loopback

Version 2 · 2026-12-04 · Member C

## Conclusion

The default 30-byte mixed-language payload passes both floating-waveform and PCM16 file loopback, with accepted CRC and no bit errors.

## Methods and parameters

The public six-function modem converts UTF-8 in MSB-first order, adds sync/byte length/CRC, modulates at 4 kHz/50 baud and demodulates with known timing and phase. The default frame has 272 bits and lasts 5.44 s. A 0.8 signal scale avoids intentional full-scale clipping when saving mono 48 kHz PCM16.

## Results

Eight frame checks cover independent CRC division, known UTF-8 vectors, empty and 255/256-byte limits, malformed frames and all single-bit flips of a 128-bit test frame. Twelve full text/BPSK cases cover six texts at two carriers. The default decoded Chinese text remains literal evidence, not a translated English result.

## Figures and source data

Research figures: Protocol description; acoustic example in Fig07. The authoritative bilingual files are in ../11_research_release/figures/en and figures/zh-CN. Older image names are compatibility aliases for the corresponding expanded composite figure.

Data files: demo_result.json; demo_frame_only.wav; demo_recovered.txt; C_modem/results/frame_checks.json. Machine values and literal payload strings remain unchanged. Full definitions and statistical caveats are in ../11_research_release/METHODS.md.

## Reproduce

```powershell
.\.venv\Scripts\python.exe -m C_modem.text_loopback
```

Run from the repository root. The command does not open the microphone unless it is specifically the manual recording command. Use the research renderer for the optimized v2 visual output.

## Limitations and course mapping

This frame-only WAV has no chirp and is not an acoustic demonstration. CRC detects rather than corrects errors; no arbitrary-error detection guarantee is made. The expected payload is used for evaluation after decoding.

The mapping follows the supplied project execution plan. Actual course-slide page numbers still need verification against the course files. Simulation results are not relabeled as measurements.

## Report contribution

The default 30-byte mixed-language payload passes both floating-waveform and PCM16 file loopback, with accepted CRC and no bit errors.

The public six-function modem converts UTF-8 in MSB-first order, adds sync/byte length/CRC, modulates at 4 kHz/50 baud and demodulates with known timing and phase. The default frame has 272 bits and lasts 5.44 s. A 0.8 signal scale avoids intentional full-scale clipping when saving mono 48 kHz PCM16. Eight frame checks cover independent CRC division, known UTF-8 vectors, empty and 255/256-byte limits, malformed frames and all single-bit flips of a 128-bit test frame. Twelve full text/BPSK cases cover six texts at two carriers. The default decoded Chinese text remains literal evidence, not a translated English result.

This frame-only WAV has no chirp and is not an acoustic demonstration. CRC detects rather than corrects errors; no arbitrary-error detection guarantee is made. The expected payload is used for evaluation after decoding.
