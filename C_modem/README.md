English (default) | [简体中文](README.zh-CN.md)

# Member C — Acoustic Modulation, Synchronization and Evaluation

**Release:** 2026-12-04, research presentation v2. English is the default; the Chinese companion contains the same current facts. This component belongs to C. The team README and the work of A, B, D1 and D2 are outside this localization scope.

## Start here

- `DELIVERY_CHECKLIST.md`: December 8 acceptance and the remaining formal handoff steps.
- `../materials/C/11_research_release/README.md`: research figures, captions, methods and bilingual report.
- `../materials/C/06_tools/README.md`: phone playback, computer recording and trial logging.
- `../materials/C/08_distance/summary.md` and `09_volume/summary.md`: all original and additional acoustic batches.

## Verified state

| Work item | Evidence and present status |
|---|---|
| December 8 technical requirements | Completed locally: analog modulation/demodulation, phase response and the initial public modem functions |
| Digital software path | UTF-8, frame construction, CRC and coherent BPSK; 32 cases and 32,768 bits without error |
| Automatic synchronization | Chirp detection and fixed phase correction; 90 predefined synthetic cases passed; seven invalid-input cases rejected |
| Real short-message transmission | OUC recovered from actual phone-to-computer recordings at 0.3 m |
| Distance data at approximately 50% volume | 0.3 m: 6/6 successes; 1 m: 4/6; 2 m: 0/6 |
| Volume data at 1 m | Approximately 30%: 3/3; 50%: 4/6; 70%: 3/3 |
| Data inventory | 24 independent recordings with known conditions, plus one early recording with unknown exact distance |
| Formal delivery | Not yet committed/pushed, handed off and accepted by M; local completion is not external acceptance |

The 1 m/50% group is shared by both comparisons. Do not count it twice. Every original failure remains in the trial ledger. Three selected successful recordings are an explicitly limited subset, not a replacement for all six trials.

## Run with the project environment

From the repository root in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m C_modem.check_bpsk
.\.venv\Scripts\python.exe -m C_modem.check_frames
.\.venv\Scripts\python.exe -m C_modem.check_sync
.\.venv\Scripts\python.exe -m C_modem.check_field_tools
```

The tests do not open the microphone. Existing dependencies are listed in the team `requirements.txt`; keep the environment, caches and temporary files inside the designated E-drive workspace.

| Experiment | Reproduction module | Results |
|---|---|---|
| Two-tone full-cycle phase response | `C_modem.phase_experiment` | `materials/C/01_phase/` |
| UTF-8 text and PCM16 file loopback | `C_modem.text_loopback` | `02_text_loopback/` |
| Synthetic delay/phase/noise synchronization | `C_modem.sync_demo`, `C_modem.check_sync` | `03_sync/` |
| 440 Hz analog, phase and carrier-offset experiments | `C_modem.analog_experiment` | `04_analog/` |
| Rectangular versus Hann-smoothed BPSK | `C_modem.pulse_experiment` | `05_pulse/` |
| Bilingual research figures from frozen derived data | `C_modem.research_figures --language both --mode both` | `11_research_release/figures/` |

Earlier experiment modules retain their numerical behavior. The research renderer is the authoritative v2 visual output; legacy image filenames are compatibility copies of the corresponding improved composite figure.

## Interfaces for D1 and D2

`common/modem.py` implements `text_to_bits`, `bits_to_text`, `build_frame`, `parse_frame`, `modulate` and `demodulate`, keeping the repository signatures. Public `demodulate` assumes complete symbols aligned at sample zero, with the same carrier frequency and phase. `C_modem.sync.receive_packet` handles chirp acquisition and fixed phase estimation outside that public function.

```python
import numpy as np
from common.constants import FS, FC1, BAUD
from common.modem import modulate, demodulate
bits = np.array([0, 1, 1, 0], dtype=np.int8)
wave = modulate(bits, FC1, BAUD, FS)
assert np.array_equal(bits, demodulate(wave, FC1, BAUD, FS))
```

Protocol details and strict parsing behavior are in `11_research_release/METHODS.md`. CRC and communication-chirp details are C's local implementation choices and still need incorporation into M's shared interface documentation.

## Acquisition and statistics

`tx` creates a versioned WAV and reference manifest. `record` opens the microphone only when explicitly run. `rx` performs decoding and logs one analysis; `rx --summary` rebuilds the aggregate. Original microphone recordings are in Git-ignored `data/raw/C/`. Reanalyzing identical audio does not create another independent recording.

Payload BER is evaluated after decoding, using a reference that is never passed to acquisition or decisions. CRC failures with an aligned, complete payload remain in the BER denominator. Missing synchronization, an incomplete reference window, no reference or an empty reference yield an unavailable BER, not zero.

## Remaining work and boundaries

The local December 8 technical work is complete. Team push/notification, D1/D2 integration, M's acceptance, actual slide-page verification, a successful demonstration video with S and final team integration remain open. A's measured 48 kHz impulse response and measurement metadata are needed later for D2's room-channel simulation, not for the first deadline.

The receiver corrects a fixed phase offset; it does not track persistent carrier frequency offset or sampling-clock drift. Results are short-payload, small-sample observations from one dormitory/device setup. Near-full-scale preamble samples, failed frames, recording order and batch differences are disclosed. The data do not establish a universally optimal volume or a universal communication range.
