r"""用途：以人工生成的文件验证收发入口/统计，不启动麦克风。

运行：.venv\Scripts\python.exe -W error -m C_modem.check_field_tools
中间文件：E盘项目外层work/field_checks；结果：C_modem/results/field_tool_checks.json。
"""

import contextlib
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np
import soundfile as sf

from common.constants import BAUD, FS, FRAME_SILENCE, PREAMBLE_DURATION, LENGTH_BITS, SYNC_WORD
from C_modem import tx
from C_modem.field_trials import (ROOT, evaluate_payload, file_digest, load_standard_wav,
                                  new_id, rebuild_index, save_pcm16)
from C_modem.rx import analyze_file
from C_modem.sync import receive_packet


class FieldToolsChecks(unittest.TestCase):
    def setUp(self):
        self.work = ROOT.parent / "work" / "field_checks" / new_id("test")
        self.work.mkdir(parents=True)
        self.output = self.work / "outputs"
        self.ledger = self.work / "ledger"
        with patch.object(tx, "TOOLS", self.output), patch.object(sys, "argv", ["tx", "--text", "OUC", "--name", "test_OUC_v1"]):
            with contextlib.redirect_stdout(io.StringIO()):
                tx.main()
        self.wav = self.output / "tx" / "test_OUC_v1.wav"
        self.reference = self.wav.with_suffix(".json")
        self.signal = load_standard_wav(self.wav)

    def analyze(self, path, **kwargs):
        return analyze_file(path, self.reference, directory=self.ledger,
                            source=kwargs.pop("source", "synthetic"), **kwargs)[0]

    def test_clean_file_and_default_compatibility(self):
        legacy = receive_packet(self.signal)
        self.assertNotIn("diagnostics", legacy)
        self.assertEqual(legacy["text"], "OUC")
        result = self.analyze(self.wav)
        self.assertTrue(result["trial"]["crc_ok"])
        self.assertTrue(result["trial"]["text_matches"])
        self.assertEqual(result["trial"]["payload_bits_compared"], 24)
        self.assertEqual(result["trial"]["payload_ber"], 0)

    def test_crc_failure_counts_payload_error_and_failed_frames(self):
        clean = self.analyze(self.wav)
        damaged = self.signal.copy()
        start = round((0.3 + PREAMBLE_DURATION + FRAME_SILENCE) * FS)
        start += (len(SYNC_WORD) + LENGTH_BITS) * round(FS / BAUD)
        damaged[start:start + round(FS / BAUD)] *= -1
        path = self.work / "damaged.wav"
        save_pcm16(path, damaged)
        bad = self.analyze(path)
        self.assertFalse(bad["trial"]["crc_ok"])
        self.assertEqual(bad["receiver"]["text"], "")
        self.assertEqual(bad["trial"]["payload_bit_errors"], 1)
        self.assertAlmostEqual(bad["trial"]["payload_ber"], 1 / 24)
        silent = self.work / "silence.wav"
        save_pcm16(silent, np.zeros_like(self.signal))
        rejected = self.analyze(silent)
        self.assertIsNone(rejected["trial"]["payload_ber"])
        group = rebuild_index(self.ledger)["groups"][0]
        self.assertEqual(group["trials"], 3)
        self.assertAlmostEqual(group["crc_pass_rate"], 1 / 3)
        self.assertAlmostEqual(group["reference_message_success_rate"], 1 / 3)
        self.assertAlmostEqual(group["conditional_payload_ber"], 1 / 48)
        self.assertEqual(group["ber_unavailable_trials"], 1)
        self.assertEqual(clean["trial"]["payload_bit_errors"], 0)

    def test_missing_and_incomplete_references_do_not_become_zero_ber(self):
        decoded = receive_packet(self.signal, diagnostics=True)
        self.assertIsNone(evaluate_payload(decoded, None)["payload_ber"])
        self.assertIsNone(evaluate_payload(decoded, "")["payload_ber"])
        cutoff = round((0.3 + PREAMBLE_DURATION + FRAME_SILENCE) * FS)
        cutoff += (len(SYNC_WORD) + LENGTH_BITS + 8) * round(FS / BAUD)
        path = self.work / "truncated.wav"
        save_pcm16(path, self.signal[:cutoff])
        result = self.analyze(path)
        self.assertFalse(result["trial"]["crc_ok"])
        self.assertIsNone(result["trial"]["payload_ber"])
        self.assertEqual(result["trial"]["ber_reason"], "incomplete reference payload window")

    def test_summary_separates_sources(self):
        self.analyze(self.wav, source="synthetic")
        self.analyze(self.wav, source="file_unverified")
        groups = rebuild_index(self.ledger)["groups"]
        self.assertEqual(len(groups), 2)
        self.assertEqual({g["source"] for g in groups}, {"synthetic", "file_unverified"})

    def test_redecoding_one_recording_is_not_an_independent_trial(self):
        self.analyze(self.wav)
        self.analyze(self.wav)
        summary = rebuild_index(self.ledger)
        self.assertEqual(summary["decode_attempts"], 2)
        self.assertEqual(summary["total_trials"], 1)
        self.assertEqual(summary["groups"][0]["trials"], 1)

    def test_standard_format_and_reference_parameters_enforced(self):
        for name, data, rate in (("wrong_rate.wav", self.signal, 44100),
                                 ("stereo.wav", np.column_stack((self.signal, self.signal)), FS)):
            path = self.work / name
            sf.write(path, data, rate, subtype="PCM_16")
            with self.assertRaises(ValueError):
                self.analyze(path)
        with self.assertRaises(ValueError):
            self.analyze(self.wav, fc=7000)

    def test_versions_are_not_overwritten(self):
        before = file_digest(self.wav)
        with patch.object(tx, "TOOLS", self.output), patch.object(sys, "argv", ["tx", "--text", "DIFFERENT", "--name", "test_OUC_v1"]):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
                tx.main()
        self.assertEqual(error.exception.code, 2)
        self.assertEqual(file_digest(self.wav), before)


def main():
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(FieldToolsChecks))
    path = ROOT / "C_modem" / "results" / "field_tool_checks.json"
    path.write_text(json.dumps(dict(tests_run=result.testsRun, failures=len(result.failures),
                                    errors=len(result.errors), passed=result.wasSuccessful(),
                                    scope="Synthetic files only; microphone not opened"), indent=2) + "\n", encoding="utf-8")
    if not result.wasSuccessful():
        raise SystemExit(1)


if __name__ == "__main__":
    main()
