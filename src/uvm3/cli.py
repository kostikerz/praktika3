"""Интерфейс командной строки ассемблера."""

import argparse
from pathlib import Path

from .assembler import parse_program
from .codec import encode_instruction, encode_program


def make_parser():
    """Описать параметры CLI."""
    parser = argparse.ArgumentParser(description="УВМ, вариант 3")
    commands = parser.add_subparsers(dest="command", required=True)
    assembler = commands.add_parser("assemble", help="Разобрать CSV")
    assembler.add_argument("source", type=Path)
    assembler.add_argument("output", type=Path)
    assembler.add_argument("--test", action="store_true")
    assembler.add_argument("--show-ir", action="store_true")
    return parser


def assemble(args):
    """Ассемблировать CSV, записать бинарный файл и вывести статистику."""
    if args.source.resolve() == args.output.resolve():
        raise ValueError("Исходный и выходной файлы должны различаться")
    program = parse_program(args.source.read_text(encoding="utf-8-sig"))
    machine_code = encode_program(program)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(machine_code)
    if args.show_ir:
        for instruction in program:
            fields = instruction.as_fields()
            print(", ".join(f"{key}={value}" for key, value in fields.items()))
    if args.test:
        for instruction in program:
            data = encode_instruction(instruction)
            print(", ".join(f"0x{value:02X}" for value in data))
    print(f"Ассемблировано команд: {len(program)}")


def main(argv=None):
    """Выполнить команду; ошибки входных данных вернуть с кодом 2."""
    parser = make_parser()
    args = parser.parse_args(argv)
    try:
        assemble(args)
    except (OSError, UnicodeError, ValueError) as error:
        parser.exit(2, f"Ошибка: {error}\n")
    return 0
