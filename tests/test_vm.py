"""Исполнение базовых команд, общая память и диагностика ошибок."""

import unittest
from pathlib import Path

from uvm3.assembler import parse_program
from uvm3.codec import encode_program
from uvm3.memory import MEMORY_SIZE, Memory
from uvm3.vm import VirtualMachine

ROOT = Path(__file__).resolve().parents[1]


def execute(text):
    """Ассемблировать текст и исполнить его на чистой машине."""
    machine = VirtualMachine(encode_program(parse_program(text)))
    machine.run()
    return machine


class VirtualMachineTests(unittest.TestCase):
    """Проверять наблюдаемый результат исполнения программы."""

    def test_copy_array(self):
        """Скопировать пять элементов, сохранив исходный массив."""
        text = (ROOT / "examples/copy_array.csv").read_text("utf-8")
        machine = execute(text)
        expected = [7, 0, 255, 1024, 65535]
        for start in (1024, 1040):
            actual = list(machine.memory.dump(start, start + 4).values())
            self.assertEqual(actual, expected)
        self.assertEqual(machine.executed, 27)

    def test_effective_address(self):
        """Запись должна учитывать и базовый регистр, и смещение."""
        machine = execute(
            "LOAD_CONST,31,1000\nLOAD_CONST,30,850\n"
            "WRITE_MEM,680,30,31\nLOAD_CONST,1,1680\nREAD_MEM,1,4"
        )
        self.assertEqual(machine.memory.read(1680), 850)
        self.assertEqual(machine.registers[4], 850)

    def test_self_modifying_code(self):
        """Запись в общую память меняет еще не исполненную команду."""
        machine = execute(
            "LOAD_CONST,0,33\nWRITE_MEM,9,0,1\nLOAD_CONST,2,1"
        )
        self.assertEqual(machine.memory.read(9), 33)
        self.assertEqual(machine.registers[2], 2)

    def test_code_is_readable_as_data(self):
        """READ_MEM может прочитать код первой команды по адресу 0."""
        machine = execute("LOAD_CONST,0,0\nREAD_MEM,0,1")
        self.assertEqual(machine.registers[1], 9)

    def test_empty_program(self):
        """Пустая программа завершится без команд."""
        machine = execute("")
        self.assertEqual(machine.executed, 0)
        self.assertEqual(machine.memory.dump(0, 0), {"0": 0})

    def test_invalid_binary(self):
        """Ошибки декодирования включают адрес команды PC."""
        for data in (b"\x7f", b"\x09", b"\x09\x00\x00\x80"):
            with self.subTest(data=data):
                with self.assertRaisesRegex(ValueError, "PC=0"):
                    VirtualMachine(data).run()

    def test_memory_boundaries(self):
        """Проверить крайние ячейки и выход за адресное пространство."""
        memory = Memory()
        memory.write(MEMORY_SIZE - 1, 65535)
        self.assertEqual(memory.read(MEMORY_SIZE - 1), 65535)
        for address in (-1, MEMORY_SIZE):
            with self.subTest(address=address):
                with self.assertRaises(ValueError):
                    memory.read(address)
        with self.assertRaises(ValueError):
            memory.write(0, -1)
        with self.assertRaises(ValueError):
            memory.dump(2, 1)


if __name__ == "__main__":
    unittest.main()
