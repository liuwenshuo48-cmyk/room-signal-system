English (default) | [简体中文](DATA_DICTIONARY.zh-CN.md)

# Data Dictionary and Translation Boundary

The original machine data remain unchanged. English field names are stable interface identifiers, not untranslated prose. Room labels and decoded UTF-8 messages preserve what was actually recorded/transmitted. Translate their interpretation in a companion document rather than rewriting evidence.

| Field/category | Definition |
|---|---|
| `source=acoustic` | User-reported microphone/phone experiment; not inferred solely from WAV contents |
| `source=synthetic` | Generated-file or modeled check; excluded from acoustic proportions |
| `distance_m=null` | Exact distance unknown; the early upper bound of 1 m is retained separately |
| `volume_percent` | Approximate phone slider setting, not measured SPL |
| `crc_ok` | Decoder accepted sync, declared length and CRC |
| `text_matches` | CRC accepted and decoded text exactly matches the provided reference |
| `payload_bits_compared` | Full reference payload size when synchronization and the window permit evaluation |
| `payload_bit_errors` | Errors in that reference-aligned payload; unavailable when no valid comparison exists |
| `payload_ber` | Errors / compared payload bits; null is unavailable, not zero |
| `ber_unavailable_trials` | Number of recordings excluded from the conditional BER denominator for stated reasons |
| `input_overflow` | Audio callback reported lost input due to buffer overflow |
| `near_full_scale_fraction` | Fraction of samples with absolute amplitude ≥0.999; not proof about every analog stage |
| `input_sha256` | Audio-content identifier used to distinguish recordings and deduplicate reanalysis |
| `original` / `additional` | Actual acquisition batches; order is not rewritten |
| `success` | CRC acceptance with correct reference text |
| `synchronization_failure` | No reliable preamble, sync mismatch or insufficient acquisition header |
| `invalid_frame` | Acquired but rejected frame, including CRC or declared-length failure |

Frozen arrays in `data/` contain only derived plotting values. The representative recording uses 1 ms min/max bounds; the quality arrays use declared 3 ms windows. Original WAVs remain local. Full-frequency PSD metrics are not computed from a cropped figure. CI columns describe nominal exact-binomial intervals; no p-values or causal effects are implied.

Code files, protocol keys, literal decoded-text `.txt` fixtures and raw machine metadata are not duplicated as translated evidence. Every human-facing explanation, README, caption and research figure has English/Chinese versions. Only C's material is localized; team-root and other-member files are unchanged.
