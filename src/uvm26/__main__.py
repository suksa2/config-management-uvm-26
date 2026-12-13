"""Командная строка УВМ."""

import argparse
from pathlib import Path

from .assembler import parse_program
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


def main() -> None:
    """Разобрать аргументы и запустить ассемблер."""
    parser = argparse.ArgumentParser(description="УВМ, вариант 26")
    commands = parser.add_subparsers(dest="command", required=True)
    assembler = commands.add_parser("assemble", help="собрать двоичный файл")
    assembler.add_argument("source", metavar="SOURCE", type=Path)
    assembler.add_argument("output", metavar="OUTPUT", type=Path)
    assembler.add_argument("--test", action="store_true", help="вывести байты")
    assembler.set_defaults(action=assemble)
    args = parser.parse_args()
    try:
        args.action(args)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
