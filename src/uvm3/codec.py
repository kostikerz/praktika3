"""Машинное представление: младший байт первым, старшие биты нулевые."""

from .isa import OPCODE_MASK, OPCODES, SPECS, make_instruction


def encode_instruction(instruction):
    """Упаковать проверенную команду в 3, 4 или 9 байт."""
    instruction = make_instruction(
        instruction.mnemonic, instruction.operands, instruction.line,
    )
    spec = SPECS[instruction.mnemonic]
    word = spec.opcode
    for field, value in zip(spec.fields, instruction.operands):
        word |= value << field.offset
    return word.to_bytes(spec.size, byteorder="little")


def instruction_spec(first_byte):
    """Найти мнемонику и формат по младшим семи битам."""
    opcode = first_byte & OPCODE_MASK
    if opcode not in OPCODES:
        raise ValueError(f"Неизвестный код операции: {opcode}")
    name = OPCODES[opcode]
    return name, SPECS[name]


def decode_instruction(data, offset=0):
    """Декодировать одну команду; вернуть ее и следующий адрес."""
    if not 0 <= offset < len(data):
        raise ValueError("Отсутствует первый байт команды")
    name, spec = instruction_spec(data[offset])
    end = offset + spec.size
    if end > len(data):
        raise ValueError(f"Оборванная команда {name} по адресу {offset}")
    word = int.from_bytes(data[offset:end], byteorder="little")
    used_bits = max(field.offset + field.width for field in spec.fields)
    if word >> used_bits:
        raise ValueError(f"Ненулевые резервные биты по адресу {offset}")
    operands = tuple(
        (word >> field.offset) & ((1 << field.width) - 1)
        for field in spec.fields
    )
    return make_instruction(name, operands), end


def encode_program(program):
    """Объединить байты команд без заголовков и разделителей."""
    return b"".join(encode_instruction(item) for item in program)
