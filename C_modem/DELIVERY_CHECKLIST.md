English (default) | [简体中文](DELIVERY_CHECKLIST.zh-CN.md)

# December 8 Technical Acceptance and Handoff

**Scope:** C's local component. Requirement source: team README, main revision `d693fa1`, sections 1.1, 1.2, 4.2 and 5. This checklist is not M's approval.

| Required by December 8 | Verifiable evidence | Local result |
|---|---|---|
| Internal analog modulation and recovery | 440 Hz DSB-SC, 4 kHz carrier; zero-phase recovery NRMSE 5.78e-6 | Complete |
| Recovery amplitude versus phase | 0/30/60/90-degree experiment; separate full-cycle 73-point two-tone experiment | Complete |
| Initial public modulate/demodulate functions | Repository signatures; 32 noiseless cases, 32,768 bits and zero errors | Complete |

The 440 Hz carrier-offset experiment, pulse smoothing, full text/frame path, automatic synchronization and acoustic trials are additional progress beyond this minimum.

## Delivery status

- [x] Local technical implementation and reproducible numerical evidence.
- [x] Bilingual figures, methods, results, limitations and C-component package.
- [x] Local regression: 32 BPSK cases; eight frame tests; 90 synchronization cases and seven rejection cases; seven field-tool tests.
- [ ] Commit and push the agreed C files to the team repository.
- [ ] D1/D2 receive the interfaces and confirm their actual integration.
- [ ] User notifies M; M verifies and marks the team progress table.

The precise statement is **technical work complete locally; formal delivery/acceptance pending**. A's measured impulse response, a demonstration video and stable 2 m reception are not prerequisites for the December 8 technical check.

## Receiver contracts

`modulate(bits, fc, baud, fs)` maps 0 to -1 and 1 to +1 and returns mono float64 samples. `demodulate` returns int8 bits, assumes known symbol start and same-frequency/same-phase carrier, and rejects incomplete symbols. fs/baud must be an integer. Shared defaults are 48 kHz, 4 kHz, 50 baud; 7 kHz is also tested.

CRC: polynomial 0x07, initial value 0, no reflection, final XOR 0; length byte and payload are covered, not the sync word. The local chirp is 0.3 s, linear, carrier ±1 kHz, followed by 0.1 s silence. M should reconcile these supplements with the shared interface documentation before team integration.

## Later dependencies

D2 needs A's measured 48 kHz impulse response and measurement metadata for room-channel convolution, BER and equalization. C provides the modem/synchronization code, sent-message references and actual recordings. Course-page verification, full-team integration, final report/PPT and a successful backup video with S remain open.
