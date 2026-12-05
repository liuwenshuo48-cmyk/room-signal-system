English (default) | [简体中文](TEXT_PLAN.zh-CN.md)

# Implementation Record: UTF-8 and frame path

Status: implemented and locally checked. This consolidated v2 record preserves the technical scope; earlier working prose is archived rather than presented as new evidence.

## Scope and verification

MSB-first UTF-8, byte length, CRC polynomial 0x07, strict parsing and PCM16 roundtrip. Eight frame tests passed.

```powershell
python -m C_modem.check_frames
```

Use the established project environment. The command does not acquire microphone audio. Results, methods and caveats are documented in materials/C and the bilingual research release.

## Completion boundary

Local technical completion is separate from repository push, team notification and M acceptance. Real recording batches and failures are preserved. Neither an implementation check nor a polished figure proves generalization to arbitrary rooms, messages or devices. Code and raw numerical evidence are unchanged by documentation localization.
