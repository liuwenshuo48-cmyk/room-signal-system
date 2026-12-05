English (default) | [简体中文](README.zh-CN.md)

# Phone Playback, Recording and Field Evaluation

## Files and conventions

The ready phone file is `tx/1204_C_OUC_v1.wav`, with its same-name JSON reference on the computer. It is 2.12 s, 48 kHz mono PCM16 and sends OUC using the established rectangular BPSK packet. The Hann experiment has not silently replaced this transmitter.

Versioned transmit outputs are in this `tx/` folder. Actual microphone WAVs and device sidecars are in Git-ignored `data/raw/C/`. Per-analysis JSONs, the rebuildable CSV and grouped summary are in `C_modem/results/field_trials/`. Existing versions are not overwritten. All commands below run from the repository root with the existing E-drive environment.

## Generate a new message version

```powershell
.\.venv\Scripts\python.exe -m C_modem.tx --text "OUC" --name 1204_C_OUC_v2
```

The reference records bytes, carrier, baud, sample rate and an audio-content identifier. Names accept letters, digits, underscore and hyphen. A name collision is an error, not permission to replace an earlier file. An explicit receiver carrier/rate that conflicts with the reference is rejected.

## Manually record one trial

Place the phone at the measured distance, select the intended approximate volume and keep orientation/computer position fixed. Prepare one playback of the same WAV. Enumerate inputs if device IDs have changed:

```powershell
.\.venv\Scripts\python.exe -m C_modem.record --list-devices
```

Device 1 was the Realtek microphone array in the reported trials. Listing devices does not record. To acquire a new version:

```powershell
.\.venv\Scripts\python.exe -m C_modem.record --seconds 15 --device 1 --name 1204_C_new_trial_v1
```

Only this manual recording command opens the microphone. After `Recording now`, leave approximately 3 s of room noise, play the phone WAV once, leave at least 3 s afterward and wait for automatic completion. Use a new name for each independent recording. The sidecar records device, actual samples/duration, overflow status, peak and near-full-scale fraction. A near-full-scale indicator is not a diagnosis of every analog stage.

## Decode and log

```powershell
.\.venv\Scripts\python.exe -m C_modem.rx "data/raw/C/1204_C_new_trial_v1.wav" --reference "materials/C/06_tools/tx/1204_C_OUC_v1.json" --source acoustic --distance-m 0.3 --volume-percent 50 --room "Dormitory" --phone "iPhone 15 Pro"
```

Replace the example conditions with actual information; the command's metadata do not measure distance or volume. Existing evidence uses the original room label from the user's report; do not change old machine values merely to change display language. The reference supplies protocol parameters and post-decoding expected text, never true timing or phase. Files must already be 48 kHz mono WAV; use the team's conversion tool for other formats rather than assuming a wrong rate.

Failed decoding exits nonzero but still writes its trial record. Keep failures. Inspect `crc_ok`, exact `text_matches`, error/bit counts and `ber_reason`, not just a zero conditional BER. Generate the current aggregate with:

```powershell
.\.venv\Scripts\python.exe -m C_modem.rx --summary
```

## Counting and source separation

The source is explicitly declared as acoustic, synthetic or file_unverified; the software cannot establish provenance from waveform contents alone. Summaries separate sources, reference, receiver settings and nominal room/device/distance/volume conditions. Reanalysis of the same audio/reference/receiver/source is counted once using the latest metadata; decoding attempts remain traceable.

CRC pass rate includes all trials in its denominator. Reference-message success also requires exact text. Conditional payload BER includes complete aligned payloads even when CRC fails, but is unavailable for missing sync/reference, incomplete payload or empty reference. It is not whole-frame BER. Do not count an unsynchronized file as error-free.

## Present evidence and remaining work

Software tool checks pass, actual microphone acquisition has succeeded and the known-condition dataset contains 24 independent recordings. Current full distance results are 6/6, 4/6 and 0/6; volume results at 1 m are 3/3, 4/6 and 3/3. Original/additional batches, overflow flags and quality findings remain in the ledger. No further identical-condition recording is needed to force success. A successful demonstration video and team integration remain to be completed.
