English (default) | [简体中文](summary.zh-CN.md)

# Volume study at 1 m with preserved batch identities

Version 2 · 2026-12-04 · Member C

## Conclusion

At 1 m, approximately 30/50/70% phone settings give 3/3, 4/6 and 3/3 successes; the 50% total includes original and additional batches.

## Methods and parameters

Phone orientation and computer position were to be held fixed, with the same dormitory/device and OUC file. The 50% initial three recordings are shared with the distance baseline. The later three 50% recordings were explicitly added after observing the first results; order and batch identity are retained.

## Results

The original 50% batch succeeds 1/3; its additional batch 3/3; all six are 4/6 with conditional payload 0/120 and one unavailable trial. The 30% and 70% groups each have 0/72 payload errors. A full-scale transient in 30% v3 occurs after the packet and is not used as the packet amplitude.

## Figures and source data

Research figures: Fig05b; Fig06. The authoritative bilingual files are in ../11_research_release/figures/en and figures/zh-CN. Older image names are compatibility aliases for the corresponding expanded composite figure.

Data files: volume_results_with_additional.csv; 50_percent_batches.csv; 50_percent_additional_summary.json; original volume_summary.json. Machine values and literal payload strings remain unchanged. Full definitions and statistical caveats are in ../11_research_release/METHODS.md.

## Reproduce

```powershell
.\.venv\Scripts\python.exe -m C_modem.rx --summary
```

Run from the repository root. The command does not open the microphone unless it is specifically the manual recording command. Use the research renderer for the optimized v2 visual output.

## Limitations and course mapping

Volume is an approximate slider value, not SPL. Sample sizes differ and order is not randomized. The observed nonmonotonic proportions do not establish an optimal level. The separate selected-three table describes only that subset and must not be presented as first or complete acquisition.

The mapping follows the supplied project execution plan. Actual course-slide page numbers still need verification against the course files. Simulation results are not relabeled as measurements.

## Report contribution

At 1 m, approximately 30/50/70% phone settings give 3/3, 4/6 and 3/3 successes; the 50% total includes original and additional batches.

Phone orientation and computer position were to be held fixed, with the same dormitory/device and OUC file. The 50% initial three recordings are shared with the distance baseline. The later three 50% recordings were explicitly added after observing the first results; order and batch identity are retained. The original 50% batch succeeds 1/3; its additional batch 3/3; all six are 4/6 with conditional payload 0/120 and one unavailable trial. The 30% and 70% groups each have 0/72 payload errors. A full-scale transient in 30% v3 occurs after the packet and is not used as the packet amplitude.

Volume is an approximate slider value, not SPL. Sample sizes differ and order is not randomized. The observed nonmonotonic proportions do not establish an optimal level. The separate selected-three table describes only that subset and must not be presented as first or complete acquisition.
