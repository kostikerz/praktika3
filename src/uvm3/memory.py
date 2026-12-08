"""Единая адресуемая память: байты команд и целочисленные данные."""

MEMORY_SIZE = 1 << 27
BYTE_MAX = 255
ZERO = 0


class Memory:
    """Разреженная память из 2^27 ячеек; отсутствующие значения равны 0."""

    def __init__(self):
        """Создать пустое общее адресное пространство."""
        self.cells = {}

    def check_address(self, address):
        """Проверить адрес в границах общего пространства."""
        if type(address) is not int or not ZERO <= address < MEMORY_SIZE:
            raise ValueError(f"Адрес вне памяти: {address}")

    def read(self, address):
        """Прочитать ячейку, по умолчанию нулевую."""
        self.check_address(address)
        return self.cells.get(address, ZERO)

    def write(self, address, value):
        """Записать неотрицательное целое; нули не хранить физически."""
        self.check_address(address)
        if type(value) is not int or value < ZERO:
            raise ValueError("Ячейка должна содержать неотрицательное целое")
        if value == ZERO:
            self.cells.pop(address, None)
        else:
            self.cells[address] = value

    def load(self, data):
        """Поместить бинарный файл в ту же память с адреса 0."""
        if len(data) > MEMORY_SIZE:
            raise ValueError("Программа не помещается в память")
        for address, value in enumerate(data):
            self.write(address, value)

    def read_bytes(self, start, size):
        """Выбрать текущие байты команды из общей памяти."""
        values = [self.read(start + offset) for offset in range(size)]
        if any(value > BYTE_MAX for value in values):
            raise ValueError("В области команды находится значение >255")
        return bytes(values)

    def dump(self, start, end):
        """Вернуть JSON-совместимый дамп включительного диапазона."""
        self.check_address(start)
        self.check_address(end)
        if start > end:
            raise ValueError("Начало диапазона больше конца")
        return {str(address): self.read(address)
                for address in range(start, end + 1)}
