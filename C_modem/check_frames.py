r"""用途：验证UTF-8、帧协议、CRC及内部BPSK文字传输；无需录音。

运行：仓库根目录 .venv\Scripts\python.exe -W error -m C_modem.check_frames
输出：标准测试报告，以及C_modem/results/frame_checks.json。
"""

import json
from pathlib import Path
import unittest

import numpy as np

from common.constants import BAUD, FC1, FC2, FS, MAX_PAYLOAD_BYTES
from common.modem import (_crc8, bits_to_text, build_frame, demodulate,
                          modulate, parse_frame, text_to_bits)


def byte_bits(data):
    return np.unpackbits(np.frombuffer(data, dtype=np.uint8), bitorder="big").astype(np.int8)


def reference_crc(data):
    # 独立参考：以整数多项式长除法计算余数，不复用逐字节CRC实现。
    dividend = int.from_bytes(data, "big") << 8
    for shift in range(len(data) * 8 - 1, -1, -1):
        if dividend & (1 << (shift + 8)):
            dividend ^= 0x107 << shift
    return dividend & 0xFF


class FrameChecks(unittest.TestCase):
    def test_known_utf8_vectors(self):
        np.testing.assert_array_equal(text_to_bits("A"), [0, 1, 0, 0, 0, 0, 0, 1])
        np.testing.assert_array_equal(text_to_bits("中"), byte_bits(bytes.fromhex("e4b8ad")))
        self.assertEqual(bits_to_text(byte_bits(bytes.fromhex("f09f9880"))), "😀")
        self.assertEqual(text_to_bits("").dtype, np.int8)
        self.assertEqual(bits_to_text(np.empty(0, dtype=np.int8)), "")

    def test_crc_against_independent_division(self):
        self.assertEqual(_crc8(b"123456789"), 0xF4)
        rng = np.random.default_rng(20261204)
        for length in (0, 1, 2, 9, 31, 255, 256):
            data = rng.integers(0, 256, length, dtype=np.uint8).tobytes()
            self.assertEqual(_crc8(data), reference_crc(data))

    def test_known_frame_layout(self):
        protected = b"\x01A"
        expected = b"\xac\xe1" + protected + bytes([reference_crc(protected)])
        frame = build_frame(text_to_bits("A"))
        np.testing.assert_array_equal(frame, byte_bits(expected))
        ok, payload = parse_frame(byte_bits(expected))
        self.assertTrue(ok)
        np.testing.assert_array_equal(payload, text_to_bits("A"))
        self.assertEqual(frame.dtype, np.int8)
        self.assertEqual(payload.dtype, np.int8)

    def test_payload_limits_and_bytes_not_characters(self):
        for text in ("", "A" * MAX_PAYLOAD_BYTES, "中" * 85):
            ok, payload = parse_frame(build_frame(text_to_bits(text)))
            self.assertTrue(ok)
            self.assertEqual(bits_to_text(payload), text)
        for text in ("A" * (MAX_PAYLOAD_BYTES + 1), "中" * 86):
            with self.assertRaises(ValueError):
                build_frame(text_to_bits(text))
        with self.assertRaises(ValueError):
            build_frame(np.array([0, 1, 0], dtype=np.int8))

    def test_all_single_bit_errors_rejected(self):
        frame = build_frame(text_to_bits("Hello, room!"))
        for index in range(frame.size):
            broken = frame.copy()
            broken[index] ^= 1
            ok, payload = parse_frame(broken)
            self.assertFalse(ok, f"Undetected single-bit error at {index}")
            self.assertEqual(payload.size, 0)

    def test_truncated_extra_and_invalid_frames(self):
        frame = build_frame(text_to_bits("hello"))
        cases = [frame[:length] for length in range(frame.size)]
        cases += [np.append(frame, 0), np.concatenate((frame, frame)),
                  np.array([[0, 1]]), np.array([0, 2]), np.array([np.nan])]
        # CRC正确但长度与实际载荷不符，也必须拒绝。
        protected = b"\x02A"
        cases.append(byte_bits(b"\xac\xe1" + protected + bytes([reference_crc(protected)])))
        for case in cases:
            ok, payload = parse_frame(case)
            self.assertFalse(ok)
            self.assertEqual(payload.dtype, np.int8)
            self.assertEqual(payload.size, 0)

    def test_malformed_utf8_and_valid_replacement_character(self):
        for data, text in ((b"\xff\xfe", "??"), (b"\xe4\xb8", "??"),
                           (b"\xe4A", "?A"), (b"ok\x80!", "ok?!")):
            self.assertEqual(bits_to_text(byte_bits(data)), text)
        self.assertEqual(bits_to_text(text_to_bits("合法替换字符：\ufffd")), "合法替换字符：\ufffd")
        self.assertEqual(bits_to_text(np.array([1, 0, 1], dtype=np.int8)), "?")
        self.assertEqual(bits_to_text(np.append(text_to_bits("A"), [1, 0])), "A?")
        with self.assertRaises(ValueError):
            bits_to_text(np.array([0, 9]))

    def test_text_through_bpsk(self):
        texts = ("", "Hello, room!", "你好，房间！", "中英 mixed 😀", "\x00\ufffd\n", "A" * 255)
        for fc in (FC1, FC2):
            for text in texts:
                with self.subTest(fc=fc, bytes=len(text.encode("utf-8"))):
                    frame = build_frame(text_to_bits(text))
                    signal = modulate(frame, fc, BAUD, FS)
                    decoded = demodulate(signal, fc, BAUD, FS)
                    np.testing.assert_array_equal(frame, decoded)
                    ok, payload = parse_frame(decoded)
                    self.assertTrue(ok)
                    self.assertEqual(bits_to_text(payload), text)


def main():
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(FrameChecks)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    summary = dict(tests_run=result.testsRun, failures=len(result.failures),
                   errors=len(result.errors), passed=result.wasSuccessful(),
                   scope="UTF-8, framing, CRC, malformed frames and synchronized noiseless BPSK")
    path = Path(__file__).resolve().parent / "results" / "frame_checks.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    if not result.wasSuccessful():
        raise SystemExit(1)


if __name__ == "__main__":
    main()
