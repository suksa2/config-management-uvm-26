"""Форматы команд учебной виртуальной машины."""

from dataclasses import dataclass
from enum import IntEnum

OPCODE_BITS = 8
ADDRESS_BITS = 12
OFFSET_BITS = 16
VALUE_BITS = 21
COMMAND_BYTES = 6
MAX_ADDRESS = (1 << ADDRESS_BITS) - 1


class Opcode(IntEnum):
    """Коды операций из задания."""

    LOAD = 15
    READ = 41
    WRITE = 6
    ASR = 34


@dataclass(frozen=True)
class Field:
    """Размер поля и поддержка отрицательной записи."""

    bits: int
    signed: bool = False


ADDRESS = Field(ADDRESS_BITS)
OFFSET = Field(OFFSET_BITS, signed=True)
CONSTANT = Field(VALUE_BITS, signed=True)


@dataclass(frozen=True)
class Command:
    """Код операции и поля команды после кода."""

    opcode: Opcode
    fields: tuple[Field, ...]


COMMANDS = {
    "load": Command(Opcode.LOAD, (ADDRESS, CONSTANT)),
    "read": Command(Opcode.READ, (OFFSET, ADDRESS, ADDRESS)),
    "write": Command(Opcode.WRITE, (ADDRESS, ADDRESS)),
    "asr": Command(Opcode.ASR, (ADDRESS, ADDRESS, ADDRESS)),
}


@dataclass(frozen=True)
class Instruction:
    """Одна команда в промежуточном представлении."""

    command: Command
    operands: tuple[int, ...]

    def format_fields(self) -> str:
        """Показать значения полей в формате контрольного примера."""
        values = (self.command.opcode.value, *self.operands)
        fields = ", ".join(
            f"{key}={value}" for key, value in zip("ABCD", values)
        )
        return f"({fields})"
