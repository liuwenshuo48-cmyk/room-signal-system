English (default) | [简体中文](README.zh-CN.md)

# C Original Acoustic Recordings

This bounded dataset contains 25 unmodified microphone WAVs and 25 capture sidecars from 4 December 2026: mono, 48 kHz, PCM16, 15 seconds each. The audio includes the phone-played OUC packet and surrounding room sound. Recording filenames and acquisition history are retained.

`recordings_manifest.csv` links each file to its capture metadata, exact audio-content hash, user-reported conditions and current baseline decoding result. Twenty-four recordings have known conditions; the first `1204_C_d03_v1.wav` has an unknown exact distance, reported as no more than 1 m, and is not assigned to the measured 0.3 m group. Phone slider levels are approximate. Original/additional batches and failed trials are not removed.

At approximately 50% volume, the measured 0.3/1/2 m groups have 6/6, 4/6 and 0/6 successful OUC receptions. At 1 m, approximately 30/50/70% groups have 3/3, 4/6 and 3/3. The 1 m/50% group is shared between comparisons. Conditional payload BER is not frame success; unavailable BER is blank/null, not zero. See C_modem/results/field_trials and materials/C/11_research_release for full methods and quality notes.

Use the matching transmitted reference in materials/C/06_tools/tx/1204_C_OUC_v1.json. For example, from the repository root:

```powershell
python -m C_modem.rx data/raw/C/1204_C_d03_v2.wav --reference materials/C/06_tools/tx/1204_C_OUC_v1.json --source acoustic --distance-m 0.3 --volume-percent 50
```

This is one explicitly enumerated C sharing batch. Root ignore rules remain for future/raw files; the entire raw directory is not generally whitelisted. Each WAV is approximately 1.44 MB, below the team's 10 MB file threshold. The dated December 4 delivery ZIPs remain snapshots without this raw-audio addition.
