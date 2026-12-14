"""The capability verdicts, without a PC: which models fit, stream, or not.

    python -m unittest discover -s tests -p "test_*.py"
"""
import os
import sys
import types
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "c"))
sys.path.insert(0, os.path.join(ROOT, "moe"))

import check as pc_check  # noqa: E402


def entry(disk_gb=12.0, ram_min_gb=11.0, ram_good_gb=13.0):
    return types.SimpleNamespace(disk_gb=disk_gb, ram_min_gb=ram_min_gb,
                                 ram_good_gb=ram_good_gb)


class Verdict(unittest.TestCase):
    def test_fits_when_the_good_ram_is_free_now(self):
        status, _reason = pc_check.verdict(entry(), total_ram_gb=16, free_ram_gb=14,
                                           disk_free_gb=100)
        self.assertEqual(status, "fits")

    def test_streams_when_only_the_total_ram_fits(self):
        status, reason = pc_check.verdict(entry(), total_ram_gb=16, free_ram_gb=6,
                                          disk_free_gb=100)
        self.assertEqual(status, "streams")
        self.assertIn("free RAM", reason)

    def test_streams_at_the_minimum_ram(self):
        status, _reason = pc_check.verdict(entry(ram_min_gb=20, ram_good_gb=32),
                                           total_ram_gb=24, free_ram_gb=10, disk_free_gb=300)
        self.assertEqual(status, "streams")

    def test_no_when_the_ram_is_below_the_minimum(self):
        status, _reason = pc_check.verdict(entry(ram_min_gb=11), total_ram_gb=8,
                                           free_ram_gb=5, disk_free_gb=100)
        self.assertEqual(status, "no")

    def test_no_when_the_disk_cannot_hold_it(self):
        status, reason = pc_check.verdict(entry(disk_gb=90), total_ram_gb=32,
                                          free_ram_gb=30, disk_free_gb=40)
        self.assertEqual(status, "no")
        self.assertIn("disk", reason)

    def test_gpu_label_tolerates_every_shape(self):
        self.assertIn("none detected", pc_check.gpu_label({}))
        self.assertEqual(pc_check.gpu_label({"windows_video": [{"name": "RTX 4070"}]}),
                         "RTX 4070")
        self.assertEqual(pc_check.gpu_label({"gpu": {"name": "Radeon 780M"}}), "Radeon 780M")


if __name__ == "__main__":
    unittest.main()
