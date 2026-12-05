r"""用途：验证无噪声、已同步的 BPSK 内部通路。

输入：固定种子生成的比特，以及已知符号序列；无需录音。
输出：C_modem/results/ 下的 CSV 和 JSON。
运行：在仓库根目录执行 .venv\Scripts\python.exe -m C_modem.check_bpsk
"""

import csv
import json
from pathlib import Path

import numpy as np

from common.constants import BAUD, BAUD_MAX, BAUD_MIN, FC1, FC2, FS
from common.modem import demodulate, modulate


SEED = 20261204
N_BITS = 1024


def expect_value_error(call):
    try:
        call()
    except ValueError:
        return
    raise AssertionError("Expected ValueError")


def main():
    # 独立的已知波形检查：避免仅靠两个函数相互往返掩盖相同错误。
    n = int(FS / BAUD)
    carrier = np.cos(2 * np.pi * FC1 * np.arange(4 * n) / FS)
    known_bits = np.array([0, 1, 1, 0], dtype=np.int8)
    expected = carrier.copy()
    expected[:n] *= -1
    expected[3 * n:] *= -1
    np.testing.assert_allclose(modulate(known_bits, FC1, BAUD), expected, atol=1e-12)
    np.testing.assert_array_equal(demodulate(expected, FC1, BAUD), known_bits)
    np.testing.assert_array_equal(demodulate(0.2 * expected, FC1, BAUD), known_bits)

    assert modulate(np.array([]), FC1, BAUD).shape == (0,)
    assert demodulate(np.array([]), FC1, BAUD).shape == (0,)
    expect_value_error(lambda: modulate(np.array([0, 2]), FC1, BAUD))
    expect_value_error(lambda: modulate(np.array([[0, 1]]), FC1, BAUD))
    expect_value_error(lambda: modulate(np.array([0]), FC1, 0))
    expect_value_error(lambda: modulate(np.array([0]), FS / 2, BAUD))
    expect_value_error(lambda: modulate(np.array([0]), FC1, 137))
    expect_value_error(lambda: demodulate(np.zeros(n + 1), FC1, BAUD))
    expect_value_error(lambda: demodulate(np.full(n, np.nan), FC1, BAUD))

    rng = np.random.default_rng(SEED)
    rows = []
    for fc in (FC1, FC2):
        for baud in (BAUD_MIN, BAUD, 100, BAUD_MAX):
            cases = {
                "random": rng.integers(0, 2, N_BITS, dtype=np.int8),
                "all_zero": np.zeros(N_BITS, dtype=np.int8),
                "all_one": np.ones(N_BITS, dtype=np.int8),
                "alternating": (np.arange(N_BITS) % 2).astype(np.int8),
            }
            for case, bits in cases.items():
                tx = modulate(bits, fc, baud)
                rx = demodulate(tx, fc, baud)
                assert tx.dtype == np.float64 and tx.ndim == 1
                assert rx.dtype == np.int8 and rx.shape == bits.shape
                assert tx.size == N_BITS * int(FS / baud)
                assert np.max(np.abs(tx)) <= 1.0
                errors = int(np.count_nonzero(bits != rx))
                assert errors == 0, (fc, baud, case, errors)
                rows.append(dict(fc_hz=fc, baud=baud, case=case,
                                 bits=N_BITS, errors=errors, ber=errors / N_BITS))

    output = Path(__file__).resolve().parent / "results"
    output.mkdir(exist_ok=True)
    with (output / "bpsk_roundtrip.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = dict(seed=SEED, fs_hz=FS, cases=len(rows),
                   total_bits=sum(row["bits"] for row in rows),
                   total_errors=sum(row["errors"] for row in rows),
                   scope="Noiseless software loopback; perfect timing and carrier phase; no acoustic test")
    (output / "bpsk_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print("PASS: known waveform, edge cases and all roundtrip cases")


if __name__ == "__main__":
    main()
