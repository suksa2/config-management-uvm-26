"""Преобразование команд между полями и машинным кодом."""

from .isa import COMMAND_BYTES, OPCODE_BITS, Instruction

BYTE_ORDER = "little"


def encode_instruction(instruction: Instruction) -> bytes:
    """Упаковать поля от младших битов к старшим."""
    word = instruction.command.opcode.value
    shift = OPCODE_BITS
    for operand, field in zip(instruction.operands, instruction.command.fields):
        word |= operand << shift
        shift += field.bits
    return word.to_bytes(COMMAND_BYTES, BYTE_ORDER)
