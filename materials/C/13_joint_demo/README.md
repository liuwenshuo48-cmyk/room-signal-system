# Dual-channel equalization demo

Offline measured classroom-IR simulation; no added noise; exact known IR. Not a live over-air test.

48 kHz; 50 baud; 4/7 kHz; epsilon=0.01.

| Carrier | Sent | Before | After |
|---|---|---|---|
| 4000 Hz | OUC | OUC / CRC passed | OUC / CRC passed |
| 7000 Hz | HELLO | — / sync word mismatch | HELLO / CRC passed |

One short-message example does not establish general reliability. See ../12_joint_integration/ for the full conditions and failures.
