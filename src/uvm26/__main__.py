"""Командная строка УВМ."""

import argparse
from pathlib import Path

from .assembler import parse_program


def assemble(args: argparse.Namespace) -> None:
    """Прочитать CSV и показать поля команд в тестовом режиме."""
    instructions = parse_program(args.source.read_text(encoding="utf-8-sig"))
    if args.test:
        for instruction in instructions:
            print(instruction.format_fields())


def main() -> None:
    """Разобрать аргументы и запустить ассемблер."""
    parser = argparse.ArgumentParser(description="УВМ, вариант 26")
    commands = parser.add_subparsers(dest="command", required=True)
    assembler = commands.add_parser("assemble", help="разобрать программу")
    assembler.add_argument("source", metavar="SOURCE", type=Path)
    assembler.add_argument("output", metavar="OUTPUT", type=Path)
    assembler.add_argument("--test", action="store_true", help="вывести поля")
    assembler.set_defaults(action=assemble)
    args = parser.parse_args()
    try:
        args.action(args)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
