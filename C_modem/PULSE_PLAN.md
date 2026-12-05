English (default) | [简体中文](PULSE_PLAN.zh-CN.md)

# Implementation Record: Rectangular/Hann spectral comparison

Status: implemented and locally checked. This consolidated v2 record preserves the technical scope; earlier working prose is archived rather than presented as new evidence.

## Scope and verification

Same 512 bits and unit-total-power PSDs; predeclared ±150 Hz band; compatibility checks without changing the main transmitter.

```powershell
python -m C_modem.pulse_experiment
```

Use the established project environment. The command does not acquire microphone audio. Results, methods and caveats are documented in materials/C and the bilingual research release.

## Completion boundary

Local technical completion is separate from repository push, team notification and M acceptance. Real recording batches and failures are preserved. Neither an implementation check nor a polished figure proves generalization to arbitrary rooms, messages or devices. Code and raw numerical evidence are unchanged by documentation localization.
