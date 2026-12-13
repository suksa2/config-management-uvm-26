"""Преобразование команд между полями и машинным кодом."""

from collections.abc import Iterator

from .isa import COMMAND_BYTES, COMMANDS, OPCODE_BITS, Instruction

BYTE_ORDER = "little"
COMMAND_BY_OPCODE = {command.opcode: command for command in COMMANDS.values()}


def encode_instruction(instruction: Instruction) -> bytes:
    """Упаковать поля от младших битов к старшим."""
    word = instruction.command.opcode.value
    shift = OPCODE_BITS
    for operand, field in zip(instruction.operands, instruction.command.fields):
        word |= operand << shift
        shift += field.bits
    return word.to_bytes(COMMAND_BYTES, BYTE_ORDER)


def decode_program(code: bytes) -> Iterator[Instruction]:
    """Декодировать команды по порядку, начиная с нулевого смещения."""
    for offset in range(0, len(code), COMMAND_BYTES):
        chunk = code[offset:offset + COMMAND_BYTES]
        if len(chunk) != COMMAND_BYTES:
            raise ValueError(f"смещение {offset}: неполная команда")
        opcode = chunk[0]
        command = COMMAND_BY_OPCODE.get(opcode)
        if command is None:
            raise ValueError(f"смещение {offset}: неизвестный код {opcode}")
        word = int.from_bytes(chunk, BYTE_ORDER) >> OPCODE_BITS
        operands = []
        for field in command.fields:
            operands.append(word & ((1 << field.bits) - 1))
            word >>= field.bits
        yield Instruction(command, tuple(operands))
