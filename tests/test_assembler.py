"""Проверки разбора команд и эталонных полей."""

import unittest
from pathlib import Path

from src.uvm26.assembler import parse_program

PROGRAMS = Path(__file__).with_name("programs")


class AssemblerTest(unittest.TestCase):
    """Проверить синтаксис CSV-программ."""

    def test_reference_fields(self):
        source = (PROGRAMS / "spec.csv").read_text(encoding="utf-8")
        fields = [command.format_fields() for command in parse_program(source)]
        self.assertEqual(fields, [
            "(A=15, B=897, C=597)",
            "(A=41, B=614, C=374, D=875)",
            "(A=6, B=320, C=620)",
            "(A=34, B=850, C=286, D=423)",
        ])

    def test_csv_quotes_and_numbers(self):
        command, = parse_program('\n "LOAD", 005, "-0x2"\n')
        self.assertEqual(command.operands, (5, 2097150))

    def test_invalid_input_reports_line(self):
        cases = ('load,1,"1', 'load,1', 'other,1', 'load,4096,0', 'write,-1,0')
        for command in cases:
            with self.subTest(command=command):
                with self.assertRaisesRegex(ValueError, "строка 2"):
                    parse_program(f"\n{command}")
