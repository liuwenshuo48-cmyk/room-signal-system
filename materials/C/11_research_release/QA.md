English (default) | [简体中文](QA.zh-CN.md)

# Quality Assurance and Reproducibility

## Numerical integrity

The v2 presentation uses saved numerical arrays and the complete deduplicated trial ledger. It does not alter microphone audio, hard decisions, frame acceptance or capture order. Known-condition acoustic count is 24; one unknown-distance record is retained but not allocated to a measured group. The shared 1 m/50% group is counted once in the study, despite appearing in two comparisons. Selected illustrative captures/windows are declared in captions.

Expected full-trial counts are distance 6/6, 4/6, 0/6 and volume 3/3, 4/6, 3/3. Conditional BER denominators and unavailable recordings remain separate. Original simulation checks, frame tests, synchronization cases and field-tool regressions remain reproducible.

## Typography and layout

Paper figures use 182.88 mm width and at least 9.5 pt text. Presentation figures are 150% larger with at least 14.25 pt text. English uses Arial and Chinese uses Microsoft YaHei; PDF embeds usable font subsets and SVG preserves editable text. Quantitative plots use white backgrounds, consistent color/line encodings, labeled units and restrained grids.

All multi-panel exports are measured after the final draw. Comparable plot rectangles and panel labels are checked at 1.5 pt tolerance. Every final PDF undergoes glyph-size and rendered text/graphic collision checks. The small-sample intervals are explained in METHODS; deterministic simulations have no fabricated error bars. Each panel and full figure is visually inspected, including Chinese glyphs.

## Document and language coverage

Unmarked Markdown is English; `.zh-CN.md` is its Chinese companion. A coverage manifest lists the pairs. The publication-style bundle contains parallel English/Chinese reports, figure captions and data dictionary. Actual payload strings, protocol identifiers and machine-readable raw values are preserved. Only C's files are in scope.

Original prose and old visual outputs are archived before replacement; the v1 ZIP remains unchanged. Compatibility image names may reference an expanded composite figure, while the release's canonical Fig01–Fig07/S1/S2 files define the current version. The archive excludes raw microphone WAVs, environments, caches, private source documents and internal scratch material.

## Final acceptance evidence

Read `qa/audit_summary.json` for final figure-PDF results, per-language/per-mode alignment and collision JSONs for geometry, and the release validation manifest for regression/package checks. Report PDFs are additionally checked from decoded text spans with a compression-aware PDF reader; the simple content-stream scanner cannot decode their layered ASCII85/Flate encoding, and that unsupported diagnostic is retained rather than called a pass. Report font/page checks are recorded separately. Rerendering without an auditor does not inherit a previous pass. A clean static or geometry check cannot establish scientific correctness, independence or generalizability; those limits remain in the report.
