English (default) | [简体中文](REPORT.zh-CN.md)

# Acoustic Text Transmission: Experiments, Evidence and Limits

## Executive result

Member C's software and experiments satisfy the local technical requirements due on December 8: analog modulation/recovery, a phase-response curve and the initial public modem functions. The work also includes a complete UTF-8/frame/CRC path, automatic start and fixed-phase correction, pulse-smoothing and carrier-offset demonstrations, and real phone-to-computer trials. Formal repository delivery, team integration and M's acceptance remain pending.

## Experimental logic

The evidence follows a progression: establish modulation in a controlled simulation; perturb phase and frequency; examine pulse-spectrum trade-offs; then test the complete short-message path in real recordings. Separate figures preserve those roles. Simulation is not described as acoustic measurement, selected examples are not additional replicates, and full-trial statistics are not replaced by a successful subset.

## Analog verification

A 440 Hz sine modulates a 4 kHz carrier at 48 kHz sampling. The two-sided spectrum contains the predicted translated components at ±3560 and ±4440 Hz. With the compensating factor-two mixer, measured gains at 0/30/60/90 degrees are approximately 0.9999942, 0.8660204, 0.4999971 and 0. The same-frequency model predicts cos(phi). The separate full-cycle two-tone test retains 73 phase points and distinguishes signed gain from a nonnegative RMS ratio.

Local frequency offsets of 1, 5 and 20 Hz generate signed beats at those frequencies. Recovery-waveform NRMSEs are approximately 4.09e-6, 4.16e-6 and 5.20e-6 against the analytic product, using a common middle 2 s interval. These are deterministic offline numerical errors, not acoustic BER or proof that persistent offset tracking is implemented.

## Pulse-spectrum experiment

One-symbol Hann smoothing is compared with rectangular BPSK using the same 512 bits and the same 4 kHz/50 baud settings. After each Welch PSD is normalized to its own full-spectrum total power, the fraction outside fc±150 Hz changes from 3.37452% to 0.0000626794%, a 47.31 dB relative-fraction reduction. Symmetric 99% power bandwidth changes from 1032 to 76 Hz. Both branches decode the principal sequence without error, and all 32 noiseless compatibility cases pass.

This comparison demonstrates a spectral redistribution for the chosen signal and filter. It does not imply a universal 47 dB room-channel improvement: average waveform power changes, centered filtering removes delay offline, and no noisy/multipath shaped-pulse link is evaluated.

## Complete communication path

The chain is text → UTF-8 → bit frame → BPSK → audio → automatic chirp acquisition → sync-based phase correction → decisions → length/CRC checks → text. The decoder only uses known protocol parameters and the sync word; the expected message is supplied later to the evaluator. Software evidence includes 32 BPSK cases with 32,768 error-free bits, eight frame tests, 90 predefined synchronization cases, seven invalid-recording categories and seven field-tool tests.

The actual phone WAV carries OUC, a 3-byte/24-bit payload in a 56-bit frame. CRC-accepted OUC has been recovered from real recordings; this establishes the near-distance short-message capability required by the plan. It does not establish arbitrary-length text performance.

## Real distance results

All original and additional trials at approximately 50% phone volume are included:

| Distance | Original batch | Additional batch | Combined successes | Conditional payload errors/bits | BER unavailable |
|---|---|---|---|---|---|
| 0.3 m | 3/3 | 3/3 | 6/6 | 0/144 | 0 |
| 1 m | 1/3 | 3/3 | 4/6 | 0/120 | 1 |
| 2 m | 0/3 | 0/3 | 0/6 | 6/48 | 4 |

The initial 2 m batch failed at preamble acquisition. The additional 2 m batch produced a sync mismatch, a CRC failure and an incorrect length field. A declared length of 131 bytes instead of 3 explains the latter receiver message of an incomplete frame; it is not evidence that the user stopped the recorder early. Failures remain scientifically relevant limits of this receiver and setup.

## Volume and batch results

At 1 m, approximately 30%, 50% and 70% volume groups give 3/3, 4/6 and 3/3 successes. The initial 50% batch had 1/3 success; the user-requested additional batch had 3/3. Both remain identifiable and contribute to the six-trial result. Equal slider values across different times do not guarantee identical gain, noise or acoustic state, and recording order was not randomized. The observations do not support declaring 30% or 70% universally better than 50%.

There are 24 independent recordings with known conditions, plus one early recording with imprecise distance retained separately. The distance and volume panels share six recordings at 1 m/50%; their sample sizes must not be added directly. The interval whiskers are nominal exact binomial intervals with stated model assumptions, not additional experiments.

## Quality, interpretation and scope

Two additional 0.3 m recordings reached digital full scale during the preamble yet decoded successfully; they remain included with quality notes. A separate transient in one 30% recording occurred after the communication packet. Whole-recording peaks are therefore not treated as direct measures of communication signal amplitude or SNR. No claim of a uniquely identified physical cause is made from these observations.

Frame success and conditional payload BER answer different questions. An aligned CRC-failed frame can have zero payload errors but a corrupted length or checksum. Conversely, an unsynchronized recording has unavailable BER, not zero. The full failure counts are essential to a faithful interpretation of the link.

## Handoff and next work

The local C component is ready for review. D1 and D2 can use the public modem functions and C's synchronization wrapper. M should reconcile the local CRC/chirp supplements with shared documentation. A's measured 48 kHz impulse response and measurement metadata are needed for D2's future room-channel convolution/equalization study; they are not needed to satisfy C's December 8 technical items.

Next steps are actual team integration, course-page verification, final report/PPT incorporation and a successful demonstration/backup video with S. Improving the 2 m link is a separate versioned investigation, not a reason to erase the frozen failures. Raw audio remains local/Git-ignored; the release provides derived evidence and traceable result records without silently changing acquisition history.
