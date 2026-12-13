"""Проверки интерпретатора и дампа памяти."""

import io
import unittest
from pathlib import Path

from src.uvm26.assembler import parse_program
from src.uvm26.machine import run_program, write_dump
from src.uvm26.machine_code import encode_instruction

PROGRAMS = Path(__file__).with_name("programs")


def run_source(source: str) -> list[int]:
    """Собрать и исполнить программу для теста."""
    commands = parse_program(source)
    return run_program(b"".join(map(encode_instruction, commands)))


class MachineTest(unittest.TestCase):
    """Проверить результаты исполнения команд."""

    def test_copy_and_dump(self):
        source = (PROGRAMS / "copy.csv").read_text(encoding="utf-8")
        memory = run_source(source)
        self.assertEqual(memory[10:14], [8, -5, 22, 0])
        output = io.StringIO()
        write_dump(memory, output, 20, 23)
        expected = "address,value\n20,8\n21,-5\n22,22\n23,0\n"
        self.assertEqual(output.getvalue(), expected)

    def test_indirect_read_with_negative_offset(self):
        memory = run_source("load,4094,15\nload,100,4095\nread,-1,100,200")
        self.assertEqual(memory[200], 15)

    def test_indirect_read_reports_invalid_address(self):
        for offset in (-1, 4096):
            with self.subTest(offset=offset):
                with self.assertRaisesRegex(ValueError, "команда 1: адрес"):
                    run_source(f"read,{offset},0,1")

    def test_arithmetic_shift_writes_to_indirect_destination(self):
        source = (PROGRAMS / "shift.csv").read_text(encoding="utf-8")
        memory = run_source(source)
        self.assertEqual(memory[300:304], [-3, 5, -1, 7])
        self.assertEqual(memory[10:14], [-9, 40, -1048576, 7])

    def test_shift_rejects_negative_count(self):
        pattern = "отрицательная величина сдвига"
        with self.assertRaisesRegex(ValueError, pattern):
            run_source("load,1,-1\nasr,1,2,3")

    def test_shift_rejects_invalid_indirect_destination(self):
        with self.assertRaisesRegex(ValueError, "адрес -1 вне диапазона"):
            run_source("load,2,-1\nasr,1,2,3")
