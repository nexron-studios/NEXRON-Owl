from __future__ import annotations

import unittest

from app.system_stats import parse_nvidia_smi


class ParseNvidiaSmiTests(unittest.TestCase):
    def test_reads_name_load_temperature_and_power(self) -> None:
        gpu = parse_nvidia_smi("NVIDIA GeForce RTX 4070, 12, 41, 23.57\r\n")

        self.assertIsNotNone(gpu)
        self.assertEqual(gpu.name, "NVIDIA GeForce RTX 4070")
        self.assertEqual(gpu.load_percent, 12.0)
        self.assertEqual(gpu.temperature_c, 41.0)
        self.assertEqual(gpu.power_w, 23.57)

    def test_unsupported_sensors_become_none(self) -> None:
        gpu = parse_nvidia_smi("Quadro P400, 3, [N/A], [Not Supported]\n")

        self.assertIsNotNone(gpu)
        self.assertIsNone(gpu.temperature_c)
        self.assertIsNone(gpu.power_w)

    def test_only_the_first_gpu_is_read(self) -> None:
        gpu = parse_nvidia_smi("First, 50, 60, 100\nSecond, 1, 30, 10\n")

        self.assertEqual(gpu.name, "First")

    def test_empty_or_malformed_output_is_no_gpu(self) -> None:
        self.assertIsNone(parse_nvidia_smi(""))
        self.assertIsNone(parse_nvidia_smi("No devices were found\n"))
        self.assertIsNone(parse_nvidia_smi("GPU, [N/A], 40, 20\n"))


if __name__ == "__main__":
    unittest.main()
