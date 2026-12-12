# A Role Material Package: Classroom and Corridor Comparison

Version: Final
Date: 2026-12-04
Role: A - Acoustic Channel Measurement

## 1. Main Findings

Three repeated measurements were conducted in both a classroom and a corridor using mobile-phone playback and recording.

The mean T10-based RT60 was:

- Classroom: 0.7435 s
- Corridor: 0.8704 s

The coefficients of variation were 2.78% and 1.95%, respectively.

The measured mean frequency responses near the carrier frequencies were:

- Classroom: 4 kHz = -5.87 dB; 7 kHz = -6.76 dB.
- Corridor: 4 kHz = -6.46 dB; 7 kHz = -17.71 dB.

These results suggest that 4 kHz is a more suitable carrier frequency for subsequent acoustic communication experiments, particularly in the corridor.

## 2. Numerical Results

- `results/result_classroom_rt60.csv`: classroom EDT, T10 and T20 estimates for all three takes.
- `results/result_corridor_rt60.csv`: corridor EDT, T10 and T20 estimates for all three takes.
- `results/result_classroom_frequency_response.csv` and `results/result_corridor_frequency_response.csv`: frequency-response data.

## 3. Figures

- classroom_vs_corridor_comparison.png
- final_t10_regression.png
- classroom_frequency_response.png
- corridor_t10_regression.png
- corridor_frequency_response.png
- valid_ir_decay_analysis.png

## 4. Experimental Parameters

- Sampling rate: 48 kHz
- Sweep: logarithmic
- Sweep frequency range: 100 Hz to 16 kHz
- Sweep duration: 8 seconds
- Aligned recording duration: 14 seconds
- Valid IR duration: approximately 3.005 seconds
- Carrier frequencies: 4 kHz and 7 kHz
- Repetitions: 3 per environment
- Playback and recording: mobile phones

## 5. Methods

1. Record the logarithmic sweep in each environment.
2. Convert the original M4A recordings into mono WAV files.
3. Align recordings with the reference sweep.
4. Estimate impulse responses using regularized frequency-domain deconvolution.
5. Analyze energy decay and estimate T10-based RT60.
6. Calculate frequency responses using the Fourier transform.
7. Compare repeated measurements and the two environments.

## 6. Limitations

- The measured response includes the frequency characteristics of the phone loudspeaker and microphone.
- Phone positioning and environmental noise may affect the measurements.
- The reported RT60 values are preliminary T10-based estimates, not certified standardized room-acoustic measurements.
- The results should be interpreted as measurements of the complete playback-room-recording system.

## 7. Report Draft

This project investigated the acoustic channel characteristics of a classroom and a corridor. A logarithmic sweep was played through a mobile phone and recorded using a mobile recording device. The recordings were converted, aligned with the reference sweep and processed using regularized frequency-domain deconvolution to estimate impulse responses.

Three repeated measurements were conducted in each environment. Energy decay curves were used to estimate reverberation time through T10 regression. The classroom produced a mean T10-based RT60 of 0.7435 s, while the corridor produced 0.8704 s. The corresponding coefficients of variation were 2.78% and 1.95%, indicating consistent repeated measurements under the experimental conditions.

Frequency-response analysis was also performed, with particular attention to the 4 kHz and 7 kHz carrier frequencies. The corridor showed substantially greater attenuation around 7 kHz than around 4 kHz. This suggests that 4 kHz may provide a more reliable carrier for subsequent acoustic communication experiments.

The measurements provide impulse-response data and preliminary channel characteristics for the later reverberation, equalization and communication experiments.
