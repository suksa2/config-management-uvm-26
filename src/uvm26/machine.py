"""Интерпретатор с отдельной памятью данных."""

import csv
from typing import TextIO

from .isa import MAX_ADDRESS, OFFSET_BITS, VALUE_BITS, Instruction, Opcode
from .machine_code import decode_program


def as_signed(value: int, bits: int) -> int:
    """Прочитать дополнительный код как знаковое целое."""
    sign = 1 << (bits - 1)
    return (value ^ sign) - sign


def check_address(address: int) -> int:
    """Проверить, что вычисленный адрес существует в памяти."""
    if not 0 <= address <= MAX_ADDRESS:
        raise ValueError(f"адрес {address} вне диапазона 0..{MAX_ADDRESS}")
    return address


def execute_instruction(instruction: Instruction, memory: list[int]) -> None:
    """Выполнить команду над памятью данных."""
    match instruction.command.opcode:
        case Opcode.LOAD:
            destination, constant = instruction.operands
            memory[destination] = as_signed(constant, VALUE_BITS)
        case Opcode.READ:
            offset, pointer, destination = instruction.operands
            address = memory[pointer] + as_signed(offset, OFFSET_BITS)
            source = check_address(address)
            memory[destination] = memory[source]
        case Opcode.WRITE:
            source, destination = instruction.operands
            memory[destination] = memory[source]
        case Opcode.ASR:
            count, pointer, source = instruction.operands
            amount = memory[count]
            if amount < 0:
                raise ValueError(f"отрицательная величина сдвига: {amount}")
            destination = check_address(memory[pointer])
            memory[destination] = memory[source] >> amount


def run_program(code: bytes) -> list[int]:
    """Выполнить команды и вернуть состояние памяти данных."""
    memory = [0] * (MAX_ADDRESS + 1)
    for index, instruction in enumerate(decode_program(code), start=1):
        try:
            execute_instruction(instruction, memory)
        except ValueError as error:
            raise ValueError(f"команда {index}: {error}") from None
    return memory


def write_dump(memory: list[int], output: TextIO, start: int, end: int) -> None:
    """Записать в CSV значения ячеек от start до end включительно."""
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(("address", "value"))
    addresses = range(start, end + 1)
    writer.writerows((address, memory[address]) for address in addresses)
