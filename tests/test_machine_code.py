"""Проверки машинного кода по спецификации варианта 26."""

import unittest
from pathlib import Path

from src.uvm26.assembler import parse_program
from src.uvm26.machine_code import encode_instruction

SOURCE = Path(__file__).with_name("programs") / "spec.csv"
REFERENCE = [
    bytes.fromhex("0F 81 53 25 00 00"),
    bytes.fromhex("29 66 02 76 B1 36"),
    bytes.fromhex("06 40 C1 26 00 00"),
    bytes.fromhex("22 52 E3 11 A7 01"),
]


class MachineCodeTest(unittest.TestCase):
    """Сравнить итог с контрольными последовательностями байтов."""

    def test_reference_bytes(self):
        source = SOURCE.read_text(encoding="utf-8")
        encoded = [encode_instruction(item) for item in parse_program(source)]
        self.assertEqual(encoded, REFERENCE)
