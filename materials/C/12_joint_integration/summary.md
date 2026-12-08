# Dual-channel offline integration

C packets → D1 mixing → A measured IR / D2 noise → optional known-IR equalization → D1 filtering and reception.

48 kHz; 50 baud; 4/7 kHz; OUC / HELLO; equalizer epsilon 0.01.

This is offline simulation, not a new over-air test. Equalization assumes the exact IR, without unknown-channel estimation. Three noise realizations reuse the same messages and IR; they do not establish room-level reliability. Peak indices are not physical propagation times. SNR includes silence and convolution tails and differs from D2's single-link active-window SNR. Unavailable payload BER stays blank; failed acquisition is not zero errors. Guard intervals / reduced-rate mitigation are not integrated because the packet receiver does not support that symbol format.

| IR | SNR (dB) | Method | Both CRC pass | Channel CRC pass |
|---|---|---|---|---|
| unit | No added noise | raw | 1/1 | 2/2 |
| unit | No added noise | known_ir_equalizer | 1/1 | 2/2 |
| unit | 30 | raw | 3/3 | 6/6 |
| unit | 30 | known_ir_equalizer | 3/3 | 6/6 |
| unit | 15 | raw | 3/3 | 6/6 |
| unit | 15 | known_ir_equalizer | 3/3 | 6/6 |
| classroom_pos1_new_take1_aligned_ir | No added noise | raw | 0/1 | 1/2 |
| classroom_pos1_new_take1_aligned_ir | No added noise | known_ir_equalizer | 1/1 | 2/2 |
| classroom_pos1_new_take1_aligned_ir | 30 | raw | 0/3 | 3/6 |
| classroom_pos1_new_take1_aligned_ir | 30 | known_ir_equalizer | 3/3 | 6/6 |
| classroom_pos1_new_take1_aligned_ir | 15 | raw | 0/3 | 3/6 |
| classroom_pos1_new_take1_aligned_ir | 15 | known_ir_equalizer | 3/3 | 6/6 |
| classroom_pos1_new_take2_aligned_ir | No added noise | raw | 0/1 | 1/2 |
| classroom_pos1_new_take2_aligned_ir | No added noise | known_ir_equalizer | 1/1 | 2/2 |
| classroom_pos1_new_take2_aligned_ir | 30 | raw | 0/3 | 3/6 |
| classroom_pos1_new_take2_aligned_ir | 30 | known_ir_equalizer | 3/3 | 6/6 |
| classroom_pos1_new_take2_aligned_ir | 15 | raw | 0/3 | 3/6 |
| classroom_pos1_new_take2_aligned_ir | 15 | known_ir_equalizer | 3/3 | 6/6 |
| classroom_pos1_new_take3_aligned_ir | No added noise | raw | 1/1 | 2/2 |
| classroom_pos1_new_take3_aligned_ir | No added noise | known_ir_equalizer | 1/1 | 2/2 |
| classroom_pos1_new_take3_aligned_ir | 30 | raw | 3/3 | 6/6 |
| classroom_pos1_new_take3_aligned_ir | 30 | known_ir_equalizer | 3/3 | 6/6 |
| classroom_pos1_new_take3_aligned_ir | 15 | raw | 3/3 | 6/6 |
| classroom_pos1_new_take3_aligned_ir | 15 | known_ir_equalizer | 3/3 | 6/6 |
| corridor_pos1_take1_aligned_ir | No added noise | raw | 0/1 | 0/2 |
| corridor_pos1_take1_aligned_ir | No added noise | known_ir_equalizer | 1/1 | 2/2 |
| corridor_pos1_take1_aligned_ir | 30 | raw | 0/3 | 0/6 |
| corridor_pos1_take1_aligned_ir | 30 | known_ir_equalizer | 3/3 | 6/6 |
| corridor_pos1_take1_aligned_ir | 15 | raw | 0/3 | 0/6 |
| corridor_pos1_take1_aligned_ir | 15 | known_ir_equalizer | 3/3 | 6/6 |
| corridor_pos1_take2_aligned_ir | No added noise | raw | 0/1 | 0/2 |
| corridor_pos1_take2_aligned_ir | No added noise | known_ir_equalizer | 1/1 | 2/2 |
| corridor_pos1_take2_aligned_ir | 30 | raw | 0/3 | 0/6 |
| corridor_pos1_take2_aligned_ir | 30 | known_ir_equalizer | 3/3 | 6/6 |
| corridor_pos1_take2_aligned_ir | 15 | raw | 0/3 | 0/6 |
| corridor_pos1_take2_aligned_ir | 15 | known_ir_equalizer | 3/3 | 6/6 |
| corridor_pos1_take3_aligned_ir | No added noise | raw | 0/1 | 0/2 |
| corridor_pos1_take3_aligned_ir | No added noise | known_ir_equalizer | 1/1 | 2/2 |
| corridor_pos1_take3_aligned_ir | 30 | raw | 0/3 | 0/6 |
| corridor_pos1_take3_aligned_ir | 30 | known_ir_equalizer | 3/3 | 6/6 |
| corridor_pos1_take3_aligned_ir | 15 | raw | 0/3 | 0/6 |
| corridor_pos1_take3_aligned_ir | 15 | known_ir_equalizer | 3/3 | 6/6 |

`trials.csv`: per-channel receiver outcomes and conditional payload BER. `results.json`: parameters, IR hashes and paired summary.
