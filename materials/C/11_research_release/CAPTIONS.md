English (default) | [简体中文](CAPTIONS.zh-CN.md)

# Figure Legends

## Figure 01: DSB-SC modulation and spectral translation

Panel a overlays the original 0.8-amplitude, 440 Hz sinusoid with its 4 kHz DSB-SC waveform over the first 10 ms. Panel b shows abs(FFT)/N on a two-sided frequency axis; original peaks are at ±440 Hz and translated peaks at ±3560 and ±4440 Hz. The original tone has amplitude 0.4 per signed-frequency line and the modulated sidebands 0.2 each. Sampling is 48 kHz and the complete 4 s signal contains integer periods; no FFT window or single-sided doubling is used. The displayed ±6 kHz range contains all principal components; full arrays and exact peak checks remain in the source experiment. This is deterministic simulation with no independent acoustic replicates or uncertainty bars.

## Figure 02: Coherent recovery under phase mismatch

Panel a shows actual sixth-order 1,200 Hz Butterworth forward-backward-filtered recovery at 0°, 30°, 60° and 90°. A steady-state 10 ms window beginning at 1 s avoids endpoint transients. Panel b compares projection gains with cos(phi); all numerical metrics use the same 1≤t<3 s interval. A factor-two local mixer compensates for the cosine-product half-amplitude term. Approximate gains are 0.9999942, 0.8660204, 0.4999971 and zero. Waveform errors use norm(m) in the denominator even at 90°; no division by an expected zero output is made. The carrier frequency is matched, so this panel isolates constant phase error rather than persistent frequency mismatch.

## Figure 03: Signed beats caused by carrier frequency offset

Panels a–c use local carrier offsets +1, +5 and +20 Hz. Gray traces are recovered 440 Hz waveforms divided by the original amplitude 0.8; blue traces are signed gain extracted by a second mixing stage and 100 Hz low-pass; dashed curves are cos(2πΔf t). Display windows are 1–3 s, 1–2 s and 1–1.4 s, chosen only for legibility. All metrics use the common middle 2 s. Measured signed-gain FFT frequencies are 1, 5 and 20 Hz; recovery NRMSE is approximately 4.09e-6, 4.16e-6 and 5.20e-6. The nonnegative envelope repeats every half signed-gain cycle and must not be mistaken for the labeled frequency. Both filter stages are offline and noncausal. No digital carrier-offset tracking is claimed.

## Figure 04: Time smoothing and the distribution of spectral power

Panel a shows the first 12 symbols of the same fixed-seed 512-bit sequence. A unit-sum, one-symbol-wide Hann kernel smooths the rectangular baseband using edge padding and centered extraction. Panel b uses identical Welch settings and independently unit-total-power-normalized one-sided PSDs. Dotted boundaries mark the predeclared fc±150 Hz interval. Panel c integrates all spectral bins within symmetric carrier-centered bands; the half-widths needed for 99% power are 516 and 38 Hz, corresponding to full widths 1032 and 76 Hz. Positive radii are shown on a logarithmic display axis; radius zero is not part of that log display, not excluded from power metrics. Relative out-of-band fractions are 3.37452% and 0.0000626794%, a 47.31 dB ratio. The PSD display floor is -120 dB/Hz only. The experiment uses one sequence, not multiple independent seed replicates. All 32 aligned/noiseless compatibility cases decoded without error; room-channel benefit is not established.

## Figure 05: Observed acoustic success proportions and small-sample uncertainty

Panel a includes every original and additional recording at approximately 50% phone volume: 6/6 successes at 0.3 m, 4/6 at 1 m and 0/6 at 2 m. Panel b includes the 1 m groups at approximately 30/50/70% volume: 3/3, 4/6 and 3/3. A success requires accepted CRC and exact OUC recovery. Points are observed proportions; whiskers are nominal 95% Clopper–Pearson intervals. Their binomial model assumes independent equal-rate trials within a condition, which sequential batches and unmeasured acoustic/gain changes may violate. No hypothesis test is performed. The six 1 m/50% recordings are shared between panels; 24 known-condition recordings support the combined study, not 30. One early recording with unknown exact distance is retained separately. The observations do not establish a universal range or optimal volume.

## Figure 06: Batch variation and complete outcome accounting

Panel a separates the original three and additional three trials for each distance at approximately 50% volume. Original/additional success counts are 3/3 versus 3/3 at 0.3 m, 1/3 versus 3/3 at 1 m and 0/3 versus 0/3 at 2 m. Whiskers use the same nominal exact-binomial definition as Fig. 5. Panel b partitions all 24 known-condition recordings into success, synchronization failure and invalid frame after acquisition. The five condition groups are disjoint. Invalid frames include CRC and declared-length failures; synchronization failures include unreliable preamble or sync mismatch. This classification explains why the BER denominator can be smaller than the trial count. Original failures are not replaced by the successful additional batch. Batch differences do not identify a physical cause without further controls.

## Figure 07: A declared example of a complete acoustic reception

The illustrative recording is the first additional 0.3 m/approximately 50% trial, explicitly selected because it passed CRC and did not reach full scale. It is not another replicate. Panel a shows the complete 15 s recording as nonoverlapping 1 ms minimum/maximum bins; this display reduction preserves timing/envelope bounds but is not a sample-resolved audio waveform. Shading identifies the detected communication packet. Panel b uses the receiver's estimated start and phase to calculate symbol statistics, normalized by the mean absolute real sync statistic. Gray ±1 reference signs are used only for post-decoding comparison. Dotted boundaries at 16, 24 and 48 bits separate sync, length, payload and CRC. All 56 decisions agree with the sent frame, including the 24 payload bits. The global success statistics still include every failed trial.

## Figure S1: Supplementary full-cycle two-tone phase response

This is the separate 100/200 Hz weighted two-tone experiment, not a second presentation of the 440 Hz dataset. Panel a uses the saved 0.2–0.23 s window to display recovery at 0°, suppression at 90° and polarity reversal at 180°. Panel b retains all 73 phase settings from 0 to 360° in 5° steps. Circles show projection gain and squares show RMS ratio; curves are cos(phi) and |cos(phi)|. Signed gain can be negative whereas RMS ratio cannot. Numerical evaluation consistently excludes 0.1 s at each filter edge. The maximum absolute gain error is approximately 2.60e-6. This deterministic numerical agreement is not a repeated acoustic precision estimate.

## Figure S2: Supplementary near-full-scale preamble examples

Three short windows illustrate the additional 0.3 m recordings. The first has no samples with absolute value at least 0.999 anywhere in the recording and is displayed 0.07 s into the preamble. The other windows are centered on the first near-full-scale sample: their complete recordings contain 188 and 17 such samples, respectively, all within the preamble rather than the data frame. Windows are approximately 3 ms and are selected for quality illustration, not random inference. Dashed lines mark the digital ±1 rails. All three trials recovered OUC and passed CRC, and all remain in aggregate results. Near/full-scale values are evidence of a quality concern; the figure alone does not identify which analog or digital stage caused it.
