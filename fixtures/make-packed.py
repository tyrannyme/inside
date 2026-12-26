#!/usr/bin/env python3
"""Writes programs byte by byte, the way packers and .NET do and linkers don't. They don't run: they only have to be
read. Prints the places the tests check.

    make-packed.py FOLDER
"""
import random, struct, sys, zlib

noise = random.Random(7)
# Bytes about as uneven as instructions are, and really compressed ones.
code = lambda n: bytes(noise.choices(range(256), [60, *[1] * 71, 25, *[1] * 66, 20, *[1] * 92, 8, *[1] * 23], k=n))
packed = zlib.compress(bytes(noise.choices(b"etaoin shrdlu,.!?0123456789\n", k=9000)), 9)[2:6002]


def up(n, to):
    return (n + to - 1) // to * to


def pe(sections, tables):
    """Each section: name, address, size in memory, flags, bytes."""
    head = b"MZ" + bytes(58) + struct.pack("<I", 64)
    head += b"PE\0\0" + struct.pack("<HHIIIHH", 0x8664, len(sections), 0, 0, 0, 240, 0x22)
    head += struct.pack("<HBBIIIIIQIIHHHHHHIIIIHHQQQQII", 0x20B, 14, 0, 0, 0, 0, 0x1000, 0x1000, 0x140000000, 4096, 512, 6, 0, 0, 0, 6, 0, 0, 0x100000, 512, 0, 2, 0, 1 << 20, 4096, 1 << 20, 4096, 0, 16)
    for i in range(16):
        head += struct.pack("<II", *tables.get(i, (0, 0)))
    at = 512
    body = b""
    for name, addr, memory, flags, data in sections:
        size = up(len(data), 512)
        head += struct.pack("<8sIIIIIIHHI", name, memory, addr, size, at if data else 0, 0, 0, 0, 0, flags)
        body += data.ljust(size, b"\0")
        at += size
    return head.ljust(512, b"\0") + body


def imports(at):
    """A list with one library and two names, a table for the addresses, and the names behind it."""
    names = b"\0\0first_thing\0" + b"\0\0second_thing\0"
    lists = at + 40
    first = lists + 48
    thunks = struct.pack("<QQQ", first, first + 14, 0)
    text = first + len(names)
    return struct.pack("<IIIII", lists, 0, 0, text, lists + 24) + bytes(20) + thunks * 2 + names + b"nothere.dll\0", (at, 40), (lists + 24, 24)


def resources(at, things):
    """Kinds, names and languages, then where each thing is, then the things."""
    n = len(things)
    texts = b""
    for kind, _ in things:
        if isinstance(kind, str):
            texts += struct.pack("<H", len(kind)) + kind.encode("utf-16le")
    second = 16 + 8 * n
    third = second + 24 * n
    entries = third + 24 * n
    text = entries + 16 * n
    data = up(text + len(texts), 8)
    out = struct.pack("<IIHHHH", 0, 0, 0, 0, 0, n)
    for i, (kind, _) in enumerate(things):
        if isinstance(kind, str):
            out += struct.pack("<II", 0x80000000 | text, 0x80000000 | second + 24 * i)
            text += 2 + 2 * len(kind)
        else:
            out += struct.pack("<II", kind, 0x80000000 | second + 24 * i)
    for i in range(n):
        out += struct.pack("<IIHHHHII", 0, 0, 0, 0, 0, 1, 1, 0x80000000 | third + 24 * i)
    for i in range(n):
        out += struct.pack("<IIHHHHII", 0, 0, 0, 0, 0, 1, 1033, entries + 16 * i)
    body = b""
    for _, thing in things:
        out += struct.pack("<IIII", at + data + len(body), len(thing), 0, 0)
        body += thing.ljust(up(len(thing), 8), b"\0")
    return (out + texts).ljust(data, b"\0") + body


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 48, 48, 8, 6, 0, 0, 0)) + chunk(b"IDAT", noise.randbytes(3000)) + chunk(b"IEND", b"")
old = struct.pack("<IiiHHIIiiII", 40, 16, 32, 1, 32, 0, 0, 0, 0, 0, 0) + bytes(range(256)) * 4 + bytes(64)
version = struct.pack("<HHH", 92, 52, 0) + "VS_VERSION_INFO\0".encode("utf-16le") + bytes(2) + struct.pack("<13I", 0xFEEF04BD, 0x10000, 1 << 16 | 2, 3 << 16 | 4, 0, 0, 0, 0, 0, 0, 0, 0, 0)
manifest = b'<assembly><requestedExecutionLevel level="requireAdministrator"/></assembly>'

# Everything in one section, called code: a little code, what it asks for, a packed program, and what it carries along.
start = code(3000)
base = 0x9000
wanted, table, addresses = imports(base + len(start))
stub = start + wanted + packed
stub = stub.ljust(up(len(stub), 4), b"\0")
carried = resources(base + len(stub), [(3, png), (3, old), (14, bytes(34)), (16, version), (24, manifest), ("LEVELS", b"level " * 50)])
where = 512 + len(start) + len(wanted)
print("packed.exe: imports", 512 + len(start), len(wanted), "packed", where, len(packed), "resources", 512 + len(stub), len(carried))
open(sys.argv[1] + "/packed.exe", "wb").write(pe(
    [(b".text", 0x1000, 0x3000, 0xC0000040, b""), (b".data", 0x4000, 0x5000, 0xC0000040, b""), (b".stub", base, len(stub + carried), 0x60000020, stub + carried)],
    {1: table, 2: (base + len(stub), len(carried)), 12: addresses}))

# .NET: tables of any kind lie between the instructions, and the header says where the rest is.
head = 0x1000
parts = [("header", bytes(72)), ("code", code(2000) + noise.randbytes(4096) + code(500)), ("metadata", b"BSJB" + b"names " * 200), ("resources", struct.pack("<I", 600) + b"text. " * 100), ("debug directory", bytes(28)), ("symbols", b"MPDB" + noise.randbytes(3000))]
at = {}
body = b""
for name, data in parts:
    at[name] = (0x1000 + len(body), len(data))
    body = (body + data).ljust(up(len(body) + len(data), 4), b"\0")
header = struct.pack("<IHHIIIIII", 72, 2, 5, *at["metadata"], 1, 0, *at["resources"]).ljust(72, b"\0")
body = header + body[72:]
to = at["debug directory"][0] - 0x1000
symbols = at["symbols"]
body = body[:to] + struct.pack("<IIHHIIII", 0, 0, 0, 0, 17, symbols[1], symbols[0], symbols[0] - 0x1000 + 512) + body[to + 28:]
open(sys.argv[1] + "/net.dll", "wb").write(pe([(b".text", 0x1000, len(body), 0x60000020, body)], {6: at["debug directory"], 14: at["header"]}))

# Linux: no list of sections, and one stretch that runs, with a packed program at its end.
start = code(4000)
size = 176 + len(start) + len(packed)
elf = b"\x7fELF\2\1\1" + bytes(9) + struct.pack("<HHIQQQIHHHHHH", 2, 62, 1, 0x4000B0, 64, 0, 0, 64, 56, 2, 64, 0, 0)
elf += struct.pack("<IIQQQQQQ", 1, 6, 0, 0x100000, 0x100000, 0, 0x200000, 4096) + struct.pack("<IIQQQQQQ", 1, 5, 0, 0x400000, 0x400000, size, size, 4096)
print("linux-packed: packed", 176 + len(start), len(packed))
open(sys.argv[1] + "/linux-packed", "wb").write(elf + start + packed)
