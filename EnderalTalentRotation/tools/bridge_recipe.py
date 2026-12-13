"""Extract only ETR's appended methods from a compiled Skyrim PEX.

The recipe translates their string references to the stock string table.
It carries no stock method bodies, properties, or complete string table.
"""

import base64
import hashlib
import struct


METHODS = {"ETR_BridgeVersion", "ETR_TryActivate", "ETR_ActivateLocked"}
OPCODE_ARGS = (0, 3, 3, 3, 3, 3, 3, 3, 3, 3, 2, 2, 2, 2, 2, 3, 3,
               3, 3, 3, 1, 2, 2, 4, 3, 4, 1, 3, 3, 3, 2, 2, 3, 3, 4, 4)


class Reader:
    def __init__(self, data):
        self.data = data
        self.offset = 0
        self.references = []

    def read(self, size):
        start = self.offset
        self.offset += size
        if self.offset > len(self.data):
            raise ValueError("Truncated Skyrim PEX")
        return self.data[start:self.offset]

    def number(self, size):
        return int.from_bytes(self.read(size), "big")

    def string(self):
        return self.read(self.number(2))

    def reference(self):
        self.references.append(self.offset)
        return self.strings[self.number(2)]

    def value(self):
        kind = self.number(1)
        if kind in (1, 2):
            return self.reference()
        return self.number({0: 0, 3: 4, 4: 4, 5: 1}[kind])

    def function(self):
        self.reference()  # Return type.
        self.reference()  # Documentation.
        self.read(5)      # User flags and function flags.
        for _ in range(2):  # Parameters, then locals.
            for _ in range(self.number(2)):
                self.reference()
                self.reference()
        for _ in range(self.number(2)):
            opcode = self.number(1)
            arguments = [self.value() for _ in range(OPCODE_ARGS[opcode])]
            if opcode in (23, 24, 25):  # Call argument count.
                for _ in range(arguments[-1]):
                    self.value()

    def parse(self):
        if self.read(8) != bytes.fromhex("fa57c0de03020001"):
            raise ValueError("Expected Skyrim PEX 3.2")
        self.read(8)  # Compilation time.
        for _ in range(3):
            self.string()
        self.string_count = self.offset
        self.strings = [self.string() for _ in range(self.number(2))]
        self.string_end = self.offset
        if self.number(1):
            self.read(8)  # Debug timestamp.
            for _ in range(self.number(2)):
                self.read(7)  # Object, state, function and debug kind.
                self.read(2 * self.number(2))
        self.read(3 * self.number(2))  # User flags.
        if self.number(2) != 1 or self.reference().lower() != b"_00e_game_talentcooldownsc":
            raise ValueError("Unexpected script objects")
        self.object_size = self.offset
        if self.offset + self.number(4) != len(self.data):
            raise ValueError("Unexpected script object size")
        self.read(10)  # Parent, documentation, flags and auto state.
        for _ in range(self.number(2)):
            self.read(8)
            self.value()
        for _ in range(self.number(2)):
            self.read(10)  # Property name, type, documentation and user flags.
            flags = self.number(1)
            if flags & 4:
                self.reference()
            else:
                if flags & 1:
                    self.function()
                if flags & 2:
                    self.function()
        if self.number(2) != 1 or self.reference():
            raise ValueError("Expected one unnamed script state")
        self.function_count = self.offset
        self.functions = {}
        for _ in range(self.number(2)):
            start = self.offset
            self.references.clear()
            name = self.reference().decode()
            self.function()
            self.functions[name] = (start, self.offset, tuple(self.references))
        if self.offset != len(self.data):
            raise ValueError("Unexpected data after script state")
        return self


def encode(data):
    return base64.b64encode(data).decode("ascii")


def make_recipe(stock_bytes, compiled_bytes):
    stock = Reader(stock_bytes).parse()
    compiled = Reader(compiled_bytes).parse()
    if compiled.functions.keys() - stock.functions.keys() != METHODS:
        raise ValueError("The compiled script must add exactly the ETR bridge methods")
    if stock.functions.keys() - compiled.functions.keys():
        raise ValueError("The compiled script is missing stock methods")

    strings = {value: index for index, value in reversed(list(enumerate(stock.strings)))}
    next_index = len(stock.strings)
    appended_strings = bytearray()
    appended_methods = bytearray()
    for name in sorted(METHODS):
        start, end, references = compiled.functions[name]
        method = bytearray(compiled_bytes[start:end])
        for position in references:
            value = compiled.strings[struct.unpack_from(">H", compiled_bytes, position)[0]]
            if value not in strings:
                strings[value] = next_index
                next_index += 1
                appended_strings += struct.pack(">H", len(value)) + value
            struct.pack_into(">H", method, position - start, strings[value])
        appended_methods += method

    edits = [
        (stock.string_count, 2, struct.pack(">H", next_index)),
        (stock.string_end, 0, appended_strings),
        (stock.object_size, 4, struct.pack(">I", len(stock_bytes) - stock.object_size + len(appended_methods))),
        (stock.function_count, 2, struct.pack(">H", len(stock.functions) + len(METHODS))),
        (len(stock_bytes), 0, appended_methods),
    ]
    installed = bytearray()
    cursor = 0
    for offset, remove, value in edits:
        installed += stock_bytes[cursor:offset] + value
        cursor = offset + remove
    Reader(installed).parse()
    return {
        "stockSize": len(stock_bytes),
        "installedSize": len(installed),
        "stockSha256": hashlib.sha256(stock_bytes).hexdigest(),
        "installedSha256": hashlib.sha256(installed).hexdigest(),
        "edits": [{"offset": offset, "remove": remove, "bytes": encode(value)}
                  for offset, remove, value in edits],
    }
