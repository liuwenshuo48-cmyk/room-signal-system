English (default) | [简体中文](README.zh-CN.md)

# C Research Release — Bilingual, English by Default

**Version 2 / 2026-12-04.** This release reorganizes C's existing verified experiments into a consistent research presentation. It does not change the decoder or reinterpret failed trials as successes.

## Read and reproduce

1. `REPORT.md`: integrated technical narrative and current conclusions.
2. `METHODS.md`: algorithms, numerical definitions, trial statistics and limitations.
3. `CAPTIONS.md`: detailed panel-by-panel figure legends.
4. `DATA_DICTIONARY.md`: machine fields, failure categories and denominator rules.
5. `QA.md`: language coverage, numerical checks and rendering validation.

Every prose file has a `.zh-CN.md` companion. Unmarked Markdown is English. Figure labels, legends and titles are separately rendered in both languages; actual transmitted strings and machine-readable raw values are evidence and are not translated in place.

## Figures

| ID | Scientific question |
|---|---|
| Fig01 | How does a 440 Hz message modulate a 4 kHz carrier and translate its spectrum? |
| Fig02 | How does carrier phase mismatch change recovered waveforms and gain? |
| Fig03 | Do 1/5/20 Hz offsets create the predicted signed beat terms? |
| Fig04 | Does Hann smoothing reduce normalized spectral leakage while preserving the tested noiseless decisions? |
| Fig05 | What are the observed distance/volume success proportions, with small-sample intervals? |
| Fig06 | How do original/additional batches and failure categories change interpretation? |
| Fig07 | What does one explicitly selected successful acoustic capture look like? |
| FigS1 | Does the separate two-tone experiment follow signed cosine gain over a full cycle? |
| FigS2 | Where do selected preamble windows show near-full-scale samples? |

English files are in `figures/en/`; Chinese files are in `figures/zh-CN/`. In each language:

- `paper/`: 182.88 mm width, minimum 9.5 pt text; editable PDF/SVG and 600 dpi PNG/TIFF.
- `presentation/`: 150% physical size, minimum 14.25 pt text; PDF/SVG and 300 dpi PNG.

The journal-sized layout is a publication-style export, not a declaration of compliance with any particular journal. Presentation exports satisfy the team's large-label requirement. Use the PDF for reliable embedded-font display; SVG keeps editable text and needs the corresponding fonts on the editing machine.

## Evidence and boundaries

All original and additional known-condition acoustic trials are included: 24 independent recordings. One early unknown-distance recording remains in the source ledger but is not assigned to a measured distance. The 1 m/50% group is shared across comparisons. Failures and near-full-scale quality findings remain visible.

At approximately 50% volume, success counts are 6/6 at 0.3 m, 4/6 at 1 m and 0/6 at 2 m. At 1 m, approximately 30/50/70% groups are 3/3, 4/6 and 3/3. These small, sequential batches do not establish an optimal volume or a universal range. Payload BER is conditional on acquisition and a complete reference window; it does not replace frame success.

## Regeneration

```powershell
.\.venv\Scripts\python.exe -m C_modem.research_figures --language both --mode both
```

This command uses frozen derived plotting data included in `data/`; it does not need the microphone recordings. `C_modem.research_data` rebuilds that cache from the original numerical archives and local microphone evidence when those sources are available. New renders without the optional alignment auditor are explicitly marked unaudited until checked; included v2 exports have recorded QA.

Technical December 8 work is complete locally. GitHub push, group notification, D1/D2 integration and M's acceptance remain pending. Raw recordings are excluded from the public-style package; use the team's approved channel if original audio is needed for review.
