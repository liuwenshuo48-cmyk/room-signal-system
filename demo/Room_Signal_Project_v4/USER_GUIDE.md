# Room Signal v4: GitHub download and program operation

This guide explains how to obtain the program from GitHub and operate its controls.

## 1. Get the program from GitHub

Repository: [liuwenshuo48-cmyk/room-signal-system](https://github.com/liuwenshuo48-cmyk/room-signal-system). Program directory: `demo/Room_Signal_Project_v4/`.

With Git installed, run in PowerShell:

```powershell
git clone https://github.com/liuwenshuo48-cmyk/room-signal-system.git "E:\信号与系统\room-signal-system"
```

If that directory is already a checkout of this repository, update it with:

```powershell
git -C "E:\信号与系统\room-signal-system" pull --ff-only
```

Confirm that `demo/Room_Signal_Project_v4/index.html` and `assets/` exist after updating. If they are absent, the current branch does not contain the program. If Git reports an existing directory or local modifications, check the checkout state. These commands do not force an overwrite.

## 2. Files and runtime

Core directory:

```text
room-signal-system/
  demo/
    Room_Signal_Project_v4/
      index.html
      Open_Demo.cmd
      USER_GUIDE.html
      USER_GUIDE.md
      USER_GUIDE.zh-CN.md
      README.md
      README.zh-CN.md
      assets/
        rough.js
        roughjs-LICENSE.txt
        A_sweep.wav
        B_dry.wav
        B_reverb_classroom.wav
        B_reverb_corridor.wav
        B_equalized_classroom.wav
        B_equalized_corridor.wav
        C_03m.wav
        C_2m.wav
        D1_dual.wav
```

| File | Function |
|---|---|
| `index.html` | Program entry |
| `Open_Demo.cmd` | Windows launcher |
| `assets/` | Audio and sketch-rendering resources |
| `USER_GUIDE.html` | Bilingual operation manual |
| `USER_GUIDE.md`, `USER_GUIDE.zh-CN.md` | English and Chinese text manuals |

Keep `assets/` beside `index.html`. Chrome or Edge can open the program. Viewing requires no Python, npm or local server. It works offline once the repository files are available locally.

## 3. Launch and general controls

1. Enter `E:\信号与系统\room-signal-system\demo\Room_Signal_Project_v4\`.
2. Double-click `index.html`, or use `Open_Demo.cmd` on Windows.
3. English is default. Click 中文 at the top right to switch, or English to return.
4. Use the nine top tabs to change sections. Switching sections resets the animation and rebuilds the display.
5. `Ctrl+0` resets browser zoom; `Ctrl++` / `Ctrl+-` changes it. `F11` enters or exits full screen. On narrow windows, navigation wraps and side-by-side panels stack.

The program does not automatically open a microphone or camera or autoplay audio. Audio playback is controlled by each player's button.

## 4. Operations in the nine sections

### 4.1 Overview

The page shows Measure → Shape → Communicate, with a phone, room and computer diagram.

1. Select a unit, classroom or corridor channel.
2. Choose No added noise or waveform SNR of 30, 15, 0, -15 or -30 dB.
3. Enable Known-IR equalizer for the equalized receiver result; disable it for the raw result.
4. Click the drawn phone or Send OUC + HELLO.
5. Over approximately 4.4 seconds, the display advances through framing, modulation, propagation and decoding. The right panel then shows both messages and CRC status or failure reasons.
6. Select a Measure, Shape or Communicate card to open that section.
7. Expand Packet structure to view the OUC frame bits and field description.

Changing conditions, language or section resets an unfinished animation. With reduced motion enabled, results appear immediately.

The animation is schematic and not scaled to physical propagation time. The program displays the selected previously computed receiver output, rather than acquiring live sound or recomputing the acoustic channel. Room reflections are suppressed for the unit channel.

### 4.2 Measure

- The top flow shows sweep, room/devices, recording and deconvolution.
- The left plot shows relative frequency responses; the right shows first-take IR envelopes.
- Below are the mean, sample SD and count for three T10-extrapolated RT60 estimates.
- The excitation player supports playing, pausing and seeking the sweep reference.

Frequency response is relative. IR envelopes are not sound-pressure measurements; peak positions are affected by preprocessing. A's across-take RT60 statistics differ from the representative-IR values in the next section.

### 4.3 Reverb

1. Select Classroom or Corridor.
2. The three players contain dry, convolved and equalized voice.
3. Use playback, pause and the seek bar. Players can overlap and must be paused individually.
4. The left panel contains envelopes; the right shows independently normalized Welch spectra.
5. The lower-right metrics give representative-IR RT60 and correlation-aligned reference reconstruction SNR.

Changing rooms updates audio, plots and values and rebuilds the players. Playback files are peak-normalized independently. Reference reconstruction SNR is not over-air communication SNR.

### 4.4 Principles

- Left: 440 Hz message and 4 kHz DSB-SC waveform.
- Right: theoretical and simulated signed gain from a two-tone phase experiment.
- The filter-order selector below switches order 2, 4 or 8 and updates leakage versus carrier spacing for both receivers.

More negative leakage power ratio means less leakage. The phase plot uses a 100/200 Hz two-tone experiment, separate from the 440 Hz modulation data.

### 4.5 Dual link

1. Select a channel and waveform SNR: 42 combinations.
2. The left panel compares both messages and CRC or failure reasons before/after equalization.
3. The analysis underneath updates for the selected condition.
4. The right panel shows transmitted, channel-plus-noise and equalized envelopes.
5. Expand Receiver parameters & input for bandwidths, preamble, seed and IR filename.

SNR includes silence and convolution tails over the full received waveform. Envelope panels use independent arbitrary-amplitude scales. Switching conditions loads the corresponding computed result.

### 4.6 Over-air

The cards show C's 0.3 m trial, C's 2 m trial and D1's dual-link trial.

- Each card contains acquisition conditions, decoded text and receiver status.
- Use its player to play, pause or seek the archived waveform.
- The 0.3 m case recovers OUC; the 2 m case lacks a reliable preamble; D1's case recovers OUC / HELLO.

This is archived playback, not live browser acquisition. Without synchronization, payload BER is unavailable, not zero.

### 4.7 BER

- Left: white-noise baseline and room model versus equivalent received Eb/N0.
- Right: symbol-rate sweep at 15 dB received waveform SNR.
- Each point contains 10,240 random bits.
- Open log-axis markers place zero observed errors at 1/N; they do not assert that the true BER equals 1/N.

This is D2's single-link long-sequence experiment, with receiver and noise definitions distinct from the dual-link short-frame cases.

### 4.8 Mitigation

The table lists method, active-symbol baud, guard, raw rate, error count and BER. Highlighted rows are 20 baud + 10 ms guard and known-IR equalization with ε = 0.01. Below are their rate and result summaries.

The table is a separate single-link experiment using the same classroom IR and reference receiver-noise variance. Raw rates exclude framing, pilot and synchronization overhead. The guarded format is not added to the dual-packet receiver.

### 4.9 Conclusions

This section summarizes room measurement, convolution and communication results, showing key values, the shared processing chain and the conditions under which conclusions apply. It has no parameter inputs.

## 5. Parameters and statuses

| Field or status | Meaning |
|---|---|
| 48 kHz | 48,000 samples per second |
| 50 baud | 50 BPSK symbols per second, 20 ms per symbol |
| 4 / 7 kHz | Carrier frequencies |
| No added noise | No extra simulated white noise; room distortion may still exist |
| Known-IR equalizer | Uses the exact impulse response of this simulated channel |
| CRC passed | Current packet passed frame validation |
| Sync-word mismatch / no reliable preamble | Acquisition failed; decoded text may be empty |
| Payload BER unavailable | No complete comparable payload; not zero errors |
| Zero observed errors | No errors in this compared batch; not a universally zero BER |
| RT60 (T10) | Reverberation-time estimate extrapolated from an early 10 dB decay segment |

## 6. Audio and display controls

Players use native browser controls: play, pause and seeking. Volume-control visibility depends on browser and window width. System settings select the output device and master volume. Players do not automatically exclude one another.

Language changes update text without altering source data. Language or tab changes rebuild the current display, so animation state and audio position may reset.

## 7. Troubleshooting

| Symptom | Action |
|---|---|
| No local v4 directory | Check whether the GitHub branch contains `demo/Room_Signal_Project_v4/`, then update the checkout |
| Git reports an existing target directory | Update an existing checkout; distinguish unrelated same-named directories |
| Missing phone or flow diagram | Check `assets/rough.js` and keep assets next to the HTML |
| WAV fails or is silent | Check the file, muted tab, system output and volume |
| Overlapping audio | Pause unwanted players individually |
| Animation ends immediately | Check reduced motion; this mode directly displays the result |
| Empty decoded text | Check selected condition and failure reason; some cases deliberately fail reception |
| Layout wide or text small | Use browser zoom and scrolling; Ctrl+0 restores normal zoom |
| GitHub only shows source | Open the downloaded checkout's `index.html` locally |
| A terminal appears on launch | The CMD file is a launcher; opening `index.html` directly is also supported |

## 8. Local data files

`provenance.json` records sources and numerical checks; `verification.json` records software-test coverage. They do not control page operation. Sketches use Rough.js, with its license in `assets/roughjs-LICENSE.txt`.
