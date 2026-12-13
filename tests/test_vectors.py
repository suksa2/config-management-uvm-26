"""Сборка, исполнение и проверка трёх примеров через CLI."""

import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = (sys.executable, "-X", "utf8", "-m", "src.uvm26")
VALUES_START = 100
COUNTS_START = 200
VECTORS = {
    "positive": ([64, 31, 255, 1, 16, 5, 0, 1024, 32767, 13],
                 [1, 2, 4, 0, 4, 3, 7, 10, 5, 2]),
    "negative": ([-1, -3, -9, -64, -127, -1024, -1048576, -8, -65, -5],
                 [1, 1, 2, 3, 4, 5, 20, 0, 6, 2]),
    "edge": ([1048575, -1048576, 0, -1, 1, -2, 32, 63, -128, 5460],
             [20, 20, 21, 21, 0, 100, 5, 6, 7, 3]),
}


def run_example(source: Path, folder: Path, length: int) -> dict[int, int]:
    """Собрать и исполнить программу, прочитать дамп обоих векторов."""
    binary = folder / "example.bin"
    dump = folder / "memory.csv"
    subprocess.run(
        (*CLI, "assemble", source, binary), cwd=ROOT, check=True,
        capture_output=True,
    )
    subprocess.run(
        (*CLI, "run", binary, dump, str(VALUES_START),
         str(COUNTS_START + length - 1)),
        cwd=ROOT, check=True, capture_output=True,
    )
    with dump.open(encoding="utf-8", newline="") as file:
        rows = csv.DictReader(file)
        return {int(row["address"]): int(row["value"]) for row in rows}


class VectorTest(unittest.TestCase):
    """Проверить перезапись первого вектора и сохранение второго."""

    def test_examples(self):
        for name, (values, counts) in VECTORS.items():
            with (
                self.subTest(program=name),
                tempfile.TemporaryDirectory() as temp,
            ):
                source = ROOT / "examples" / f"vector_{name}.csv"
                memory = run_example(source, Path(temp), len(values))
                for index, (value, count) in enumerate(zip(values, counts)):
                    result = memory[VALUES_START + index]
                    self.assertEqual(result, value >> count)
                    self.assertEqual(memory[COUNTS_START + index], count)
