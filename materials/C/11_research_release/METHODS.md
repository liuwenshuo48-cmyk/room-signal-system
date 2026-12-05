English (default) | [简体中文](METHODS.zh-CN.md)

# Methods and Statistical Definitions

## 1. Common signal conventions

The shared sampling rate is 48,000 Hz, mono. Default communication carrier and symbol rate are 4,000 Hz and 50 baud, giving 960 samples per symbol. The 7,000 Hz carrier is available to D1 and is included in compatibility checks. Public modulation requires integer fs/baud, maps bit 0 to -1 and bit 1 to +1, and multiplies the rectangular baseband by a continuous cosine carrier. It returns one-dimensional float64 samples with a peak no greater than one.

Public demodulation multiplies by the same-frequency/same-phase carrier, sums within each complete symbol and decides from the sign. The input must already be aligned at the first symbol. This integrate-and-dump decision is the rectangular-symbol matched-filter statistic used here; it is not claimed to be an implementation of every low-pass/center-sampling receiver described in the plan.

## 2. UTF-8, frames and CRC

Text becomes UTF-8 bytes, with the most significant bit first within each byte. Length is the number of bytes, not characters; valid payload sizes are 0–255 bytes. `build_frame` adds the 16-bit sync word 1010110011100001, an 8-bit length, payload and 8-bit CRC. It does not add the audio chirp. `parse_frame` accepts exactly one complete bit frame beginning at the sync word and rejects truncation or extra bits.

CRC width is 8 bits, polynomial 0x07, initial value 0, no input/output reflection and final XOR 0. Coverage is the length byte followed by payload bytes; the sync word is checked separately. An independent integer-polynomial-division test and a known check vector validate the implementation. CRC is error detection, not correction, and cannot guarantee detection of arbitrary multiple-bit errors.

Invalid UTF-8 bytes become question marks; valid U+FFFD characters are retained. An incomplete trailing byte becomes one question mark. Invalid bit values or dimensions remain argument errors. Failed frames do not release decoded text.

## 3. Analog and phase experiments

The plan-aligned example uses m(t)=0.8 sin(2π·440t) and s(t)=m(t)cos(2π·4000t), sampled for 4 s. Coherent recovery multiplies s(t) by twice the local cosine and applies a sixth-order Butterworth low-pass at 1,200 Hz using forward-backward SOS filtering. The factor two compensates for the cosine-product factor one half. Without it, gains would be halved but would still be proportional to cos(phi).

Phase offsets are 0, 30, 60 and 90 degrees. Numerical gain is the projection dot(y,m)/dot(m,m). Waveform NRMSE is norm(y−m·cos(phi))/norm(m), avoiding division by a nearly zero expected output at 90 degrees. All conditions use the same steady-state evaluation interval, 1≤t<3 s, leaving 1 s at each end for filter-edge isolation. Actual steady-state waveforms, rather than only an analytic sketch, are shown.

A separate earlier experiment uses a weighted 100/200 Hz two-tone message, 500 Hz low-pass and a 0–360-degree sweep in 5-degree steps. Its 73 points are retained as supplementary evidence, not relabeled as 440 Hz data. Signed gain is compared with cos(phi); RMS(y)/RMS(m), a nonnegative quantity, is compared with |cos(phi)|.

## 4. Frequency offset

With local carrier fc+Δf and zero phase offset, the expected recovered signal is m(t)cos(2πΔf t). Predeclared Δf values are +1, +5 and +20 Hz. A second mixing operation using the known 440 Hz sine and a sixth-order 100 Hz low-pass extracts signed gain without dividing samplewise by a signal that crosses zero. The same middle 2 s interval is used for all numerical errors and the signed-gain FFT; its frequency-bin spacing is 0.5 Hz.

Display windows differ only to make the three beat rates legible. The nonnegative envelope |cos(2πΔf t)| repeats every half-cycle; do not confuse that repetition with the reported signed-gain frequency. This experiment demonstrates offset effects and does not add frequency tracking to the digital receiver.

## 5. Pulse smoothing and spectral normalization

One fixed generator seed, 20261204, creates 512 bits. The rectangular and smoothed branches use identical bits, carrier and rate. Smoothing convolves the rectangular baseband with a unit-sum symmetric Hann kernel spanning one 20 ms symbol: 961 samples including both endpoints. Edge-value extension and centered extraction retain length and remove the known offline delay. This is Hann convolution smoothing, not a root-raised-cosine/Nyquist pulse-shaping claim.

Both PSD estimates use one-sided Welch density, a 48,000-sample Hann analysis window, 24,000-sample overlap and no detrending. The 10.24 s signal gives 19 overlapping segments and 1 Hz frequency spacing. This 1 s analysis window is distinct from the 20 ms smoothing kernel.

Each PSD is divided by its full-spectrum integral, so its discrete integral equals one. The predeclared in-band interval is fc±150 Hz, including boundary bins. Out-of-band fraction is the power outside that interval divided by total power. Improvement is 10log10(rectangular fraction / smoothed fraction). The symmetric 99% bandwidth is twice the smallest carrier-centered radius containing at least 99% of power; it is not a first-null or strict cutoff bandwidth. All 24,001 positive-frequency bins are used for metrics. Log plots use a positive display floor of 1e-12; that floor does not enter the metrics.

The original waveform mean-square powers are also reported because equal-peak smoothing lowers mean power. A unit-power spectral comparison does not establish improved BER at a fixed phone volume. Thirty-two compatibility conditions combine two carriers, four symbol rates and random/constant/alternating sequences, with 128 bits each; these are noiseless, aligned tests, not room-channel experiments.

## 6. Acquisition and fixed phase correction

The audio packet is a 0.3 s linear chirp centered on the chosen carrier with a ±1 kHz sweep and Tukey alpha 0.1, then 0.1 s silence, then the BPSK bit frame. The receiver uses complex-template correlation magnitude, normalized by sliding signal energy and template energy with a factor sqrt(2). The threshold 0.35 was fixed before the reported field trials. It selects the strongest candidate, not all possible frames.

The known chirp/silence durations determine the data start. Complex mixing and per-symbol integration yield I/Q statistics. Multiplying the first 16 symbol statistics by the known sync signs and summing estimates fixed phase; rotation produces hard decisions. The sync word, declared length and CRC must pass before text is released. The optional diagnostics preserve hard decisions for post-decoding evaluation. The sent reference is not supplied to acquisition, phase estimation or decisions.

Synthetic validation uses Hilbert analytic-signal phase rotation, sample delays and seeded AWGN. SNR refers to the mean power of the phase/gain-adjusted packet, including its internal silence but excluding external padding. These checks do not reproduce a measured room response and do not replace D2's channel study.

## 7. Acoustic acquisition and trial accounting

The user played the same 2.12 s OUC WAV on an iPhone 15 Pro and recorded with a Realtek microphone array in a dormitory. Each recording is 15 s, 48 kHz, mono PCM16. Distances and slider levels are user-reported nominal settings; volume is approximate and is not calibrated SPL. Instructions held phone orientation/computer position fixed, but these controls were not independently instrumented. Recording order was not randomized.

There are 24 known-condition independent recordings: six at each of 0.3/1/2 m near 50% volume, plus three each at 1 m near 30% and 70%. The six 1 m/50% recordings are shared by distance and volume analyses. One early unknown-distance recording remains separately traceable and is not assigned to a measured group. Repeated decoding of identical audio is deduplicated; it does not create another acoustic replicate. Original and additional batches remain identifiable.

Frame/reference-message success requires CRC acceptance and exact agreement with the sent text. Conditional payload BER uses all reference payload bits only when the sync word is accepted, the complete reference window is available and the reference is nonempty. An aligned CRC-failed frame still contributes to BER. No sync, an incomplete window, missing reference or empty payload gives unavailable BER. Error counts and bit denominators, plus unavailable-trial counts, are reported alongside success counts.

Nominal 95% Clopper–Pearson intervals are computed using SciPy's exact binomial proportion interval. Their model assumes independent equal-success-probability recordings within a nominal condition. Small, sequential batches, gain changes or varying acoustic conditions may violate that assumption; intervals are descriptive model-based uncertainty, not causal or long-term reliability guarantees. No hypothesis test or multiple-comparison claim is made.

## 8. Evidence preservation and remaining limitations

No failed trial is removed from aggregate inference. Near-full-scale findings remain in quality metadata: two additional 0.3 m preambles contain such samples; a 30% recording has a separate transient after the packet. No audio samples are repaired for this release. A representative successful recording and quality windows are explicitly selected illustrations, not additional replicates or replacements for the aggregates.

The receiver does not estimate ongoing carrier frequency offset or clock drift, perform multipath equalization or search continuous multi-frame streams. A's measured impulse response has not yet been incorporated. Results use a short three-byte message and one device/room setup; a universal optimal volume, maximum range or zero long-term BER is not established.
