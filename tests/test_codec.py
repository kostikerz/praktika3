"""Побайтовая совместимость со спецификацией и границы кодека."""

import unittest

from uvm3.codec import decode_instruction, encode_instruction
from uvm3.isa import SPECS, make_instruction

SPECIFICATION_CASES = (
    ("LOAD_CONST", (20, 850), "09 2A 35 00"),
    ("READ_MEM", (1, 4), "80 40 00"),
    ("WRITE_MEM", (680, 27, 14), "49 54 61 3B"),
    ("SHL", (651, 0, 97), "C2 45 01 00 80 30 00 00 00"),
)


class CodecTests(unittest.TestCase):
    """Проверять независимые эталонные байты, а не только round-trip."""

    def test_exact_specification_bytes(self):
        """Четыре бинарные последовательности должны совпасть с PDF."""
        for name, operands, expected_hex in SPECIFICATION_CASES:
            with self.subTest(name=name):
                expected = bytes.fromhex(expected_hex)
                command = make_instruction(name, operands)
                self.assertEqual(encode_instruction(command), expected)
                decoded, end = decode_instruction(expected)
                self.assertEqual(decoded, command)
                self.assertEqual(end, len(expected))

    def test_field_boundaries(self):
        """Не терять старшие биты полей, включая 66-битную команду."""
        for name, spec in SPECS.items():
            for maximum in (False, True):
                values = tuple(
                    (1 << field.width) - 1 if maximum else 0
                    for field in spec.fields
                )
                command = make_instruction(name, values)
                data = encode_instruction(command)
                with self.subTest(name=name, maximum=maximum):
                    self.assertEqual(len(data), spec.size)
                    self.assertEqual(decode_instruction(data)[0], command)

    def test_invalid_machine_code(self):
        """Отклонить неизвестные, оборванные команды и резервные биты."""
        for data in (b"", b"\x7f", b"\x09", b"\x09\x00\x00\x80"):
            with self.subTest(data=data):
                with self.assertRaises(ValueError):
                    decode_instruction(data)

    def test_decode_offset(self):
        """Правильно декодировать команду после предыдущей команды."""
        data = bytes.fromhex("09 2A 35 00 80 40 00")
        command, end = decode_instruction(data, 4)
        self.assertEqual(command.operands, (1, 4))
        self.assertEqual(end, len(data))


if __name__ == "__main__":
    unittest.main()
