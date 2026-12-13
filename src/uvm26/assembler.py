"""Разбор CSV-программы."""

import csv
import io

from .isa import COMMANDS, Field, Instruction


def parse_operand(token: str, field: Field) -> int:
    """Преобразовать десятичное или шестнадцатеричное число в биты поля."""
    token = token.strip()
    base = 16 if token.lstrip("+-").lower().startswith("0x") else 10
    try:
        value = int(token, base)
    except ValueError:
        raise ValueError(f"некорректное число {token!r}") from None

    minimum = -(1 << (field.bits - 1)) if field.signed else 0
    if not minimum <= value < (1 << field.bits):
        raise ValueError(f"число {value} не помещается в {field.bits} бит")
    return value & ((1 << field.bits) - 1)


def parse_instruction(row: list[str]) -> Instruction:
    """Разобрать одну строку CSV."""
    mnemonic, *operands = row
    command = COMMANDS.get(mnemonic.strip().lower())
    if command is None:
        raise ValueError(f"неизвестная команда {mnemonic!r}")
    if len(operands) != len(command.fields):
        expected = len(command.fields)
        raise ValueError(f"для {mnemonic} нужно операндов: {expected}")
    values = tuple(
        parse_operand(token, field)
        for token, field in zip(operands, command.fields)
    )
    return Instruction(command, values)


def parse_program(source: str) -> list[Instruction]:
    """Преобразовать CSV-программу в список команд."""
    reader = csv.reader(io.StringIO(source), skipinitialspace=True, strict=True)
    instructions = []
    try:
        for row in reader:
            if not row or (len(row) == 1 and not row[0].strip()):
                continue
            instructions.append(parse_instruction(row))
    except (csv.Error, ValueError) as error:
        raise ValueError(f"строка {reader.line_num}: {error}") from None
    return instructions
