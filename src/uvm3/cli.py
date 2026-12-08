"""Интерфейс командной строки ассемблера."""

import argparse
import json
from pathlib import Path

from .assembler import parse_program
from .codec import encode_instruction, encode_program
from .vm import VirtualMachine


def make_parser():
    """Описать параметры CLI."""
    parser = argparse.ArgumentParser(description="УВМ, вариант 3")
    commands = parser.add_subparsers(dest="command", required=True)
    assembler = commands.add_parser("assemble", help="Разобрать CSV")
    assembler.add_argument("source", type=Path)
    assembler.add_argument("output", type=Path)
    assembler.add_argument("--test", action="store_true")
    assembler.add_argument("--show-ir", action="store_true")
    interpreter = commands.add_parser("run", help="Исполнить бинарный файл")
    interpreter.add_argument("binary", type=Path)
    interpreter.add_argument("dump", type=Path)
    interpreter.add_argument("--range", required=True, type=parse_range)
    return parser


def parse_range(text):
    """Прочитать включительный диапазон START:END."""
    try:
        start, end = (int(value) for value in text.split(":"))
        memory = VirtualMachine(b"").memory
        memory.check_address(start)
        memory.check_address(end)
        if start > end:
            raise ValueError("Начало диапазона больше конца")
        return start, end
    except ValueError as error:
        raise argparse.ArgumentTypeError(
            f"Диапазон должен иметь вид START:END: {error}"
        ) from error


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


def interpret(args):
    """Исполнить бинарный файл и сохранить выбранные ячейки в JSON."""
    if args.binary.resolve() == args.dump.resolve():
        raise ValueError("Бинарный файл и дамп должны различаться")
    machine = VirtualMachine(args.binary.read_bytes())
    count = machine.run()
    data = machine.memory.dump(*args.range)
    args.dump.parent.mkdir(parents=True, exist_ok=True)
    args.dump.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Выполнено команд: {count}")


def main(argv=None):
    """Выполнить команду; ошибки входных данных вернуть с кодом 2."""
    parser = make_parser()
    args = parser.parse_args(argv)
    try:
        actions = {"assemble": assemble, "run": interpret}
        actions[args.command](args)
    except (OSError, UnicodeError, ValueError) as error:
        parser.exit(2, f"Ошибка: {error}\n")
    return 0
