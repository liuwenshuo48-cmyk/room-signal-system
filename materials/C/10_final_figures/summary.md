English (default) | [简体中文](summary.zh-CN.md)

# Complete-trial acoustic figure data

Version 2 · 2026-12-04 · Member C

## Conclusion

The optimized v2 composite figures replace the earlier oversized single-panel presentation while preserving all numerical observations.

## Methods and parameters

Success requires CRC acceptance and exact OUC. Exact binomial intervals are nominal model-based uncertainty. The six 1 m/50% recordings are shared between distance and volume comparisons; 24 independent known-condition recordings support the combined study.

## Results

Distances 0.3/1/2 m give 6/6, 4/6, 0/6; volumes 30/50/70% at 1 m give 3/3, 4/6, 3/3. The all-trial figures do not use the selected successful three-recording subset as their denominator.

## Figures and source data

Research figures: Fig05; Fig06. The authoritative bilingual files are in ../11_research_release/figures/en and figures/zh-CN. Older image names are compatibility aliases for the corresponding expanded composite figure.

Data files: figure_data.json (v1 snapshot); ../11_research_release/data/distance_groups.csv; volume_groups.csv. Machine values and literal payload strings remain unchanged. Full definitions and statistical caveats are in ../11_research_release/METHODS.md.

## Reproduce

```powershell
.\.venv\Scripts\python.exe -m C_modem.research_figures --language both --mode both
```

Run from the repository root. The command does not open the microphone unless it is specifically the manual recording command. Use the research renderer for the optimized v2 visual output.

## Limitations and course mapping

Intervals assume independent equal-rate trials within a nominal setting. Sequential small batches, acoustic/gain variation and approximate controls prevent a causal interpretation or a universal reliability claim. See the updated methods and captions.

The mapping follows the supplied project execution plan. Actual course-slide page numbers still need verification against the course files. Simulation results are not relabeled as measurements.

## Report contribution

The optimized v2 composite figures replace the earlier oversized single-panel presentation while preserving all numerical observations.

Success requires CRC acceptance and exact OUC. Exact binomial intervals are nominal model-based uncertainty. The six 1 m/50% recordings are shared between distance and volume comparisons; 24 independent known-condition recordings support the combined study. Distances 0.3/1/2 m give 6/6, 4/6, 0/6; volumes 30/50/70% at 1 m give 3/3, 4/6, 3/3. The all-trial figures do not use the selected successful three-recording subset as their denominator.

Intervals assume independent equal-rate trials within a nominal setting. Sequential small batches, acoustic/gain variation and approximate controls prevent a causal interpretation or a universal reliability claim. See the updated methods and captions.
