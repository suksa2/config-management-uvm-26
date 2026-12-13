"""Командная строка УВМ."""

import argparse
from pathlib import Path

from .assembler import parse_program
from .isa import MAX_ADDRESS
from .machine import run_program, write_dump
from .machine_code import encode_instruction


def assemble(args: argparse.Namespace) -> None:
    """Собрать двоичный файл, при необходимости вывести его байты."""
    instructions = parse_program(args.source.read_text(encoding="utf-8-sig"))
    encoded = [encode_instruction(item) for item in instructions]
    size = args.output.write_bytes(b"".join(encoded))
    print(f"Размер: {size} байт")
    if args.test:
        for command in encoded:
            print(", ".join(f"0x{byte:02X}" for byte in command))


def run(args: argparse.Namespace) -> None:
    """Исполнить двоичную программу и сохранить указанный участок памяти."""
    if not 0 <= args.start <= args.end <= MAX_ADDRESS:
        raise ValueError(
            f"диапазон должен удовлетворять 0 <= START <= END <= {MAX_ADDRESS}"
        )
    memory = run_program(args.binary.read_bytes())
    with args.dump.open("w", encoding="utf-8", newline="") as output:
        write_dump(memory, output, args.start, args.end)


def main() -> None:
    """Разобрать аргументы и запустить подкоманду."""
    parser = argparse.ArgumentParser(description="УВМ, вариант 26")
    commands = parser.add_subparsers(dest="command", required=True)
    assembler = commands.add_parser("assemble", help="собрать двоичный файл")
    assembler.add_argument("source", metavar="SOURCE", type=Path)
    assembler.add_argument("output", metavar="OUTPUT", type=Path)
    assembler.add_argument("--test", action="store_true", help="вывести байты")
    assembler.set_defaults(action=assemble)

    interpreter = commands.add_parser("run", help="выполнить двоичный файл")
    interpreter.add_argument("binary", metavar="BINARY", type=Path)
    interpreter.add_argument("dump", metavar="DUMP", type=Path)
    interpreter.add_argument("start", metavar="START", type=int)
    interpreter.add_argument("end", metavar="END", type=int)
    interpreter.set_defaults(action=run)
    args = parser.parse_args()
    try:
        args.action(args)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
