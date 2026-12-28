#!/usr/bin/env python3
"""Runs a built inside on the programs in fixtures/, on itself, and on things it should refuse.

    .github/smoke-test.py ./inside
"""
import json, os, re, subprocess, sys, tempfile

inside = os.path.abspath(sys.argv[1])
top = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(top)
sys.stdout.reconfigure(encoding="utf-8")
env = {k: v for k, v in os.environ.items() if k not in ("NO_COLOR", "TERM")} | {"TERM": "xterm-256color"}


def run(*args, code=0, cwd=top):
    done = subprocess.run([inside, *args], capture_output=True, cwd=cwd, env=env)
    if done.returncode != code:
        sys.exit(f"inside {args} ended with {done.returncode}, not {code}: {done.stderr.decode(errors='replace')}")
    return (done.stderr if code else done.stdout).decode()


def read(path):
    with open(path, "rb") as f:
        return f.read()


version = re.search(r'version: "(.+?)"', read("package.blood").decode())[1]
if run("--version") != f"inside {version}\n":
    sys.exit(f"--version doesn't say {version}")

# Every byte is counted once, and the file stays as it was.
fixtures = sorted(e.path for e in os.scandir("fixtures") if e.is_file() and not e.name.startswith("make"))
for path in [*fixtures, inside]:
    before = read(path)
    out = json.loads(run("--json", "--all", path))
    at = 0
    for part in out["parts"]:
        if part["at"] != at:
            sys.exit(f"{path}: a part starts at {part['at']}, not {at}")
        at += part["size"]
    if at != len(before) or read(path) != before:
        sys.exit(f"{path}: the parts are {at} bytes, the file is {len(before)}, or it was changed")

# Itself was last. It's for this system, and finds the libraries it runs with.
wanted = {"linux": "ELF", "darwin": "Mach-O", "win32": "PE"}[sys.platform]
if out["format"] != wanted:
    sys.exit(f"it calls itself {out['format']}, not {wanted}")
if sys.platform == "linux" and not (out["libraries"] and all(l["found"] for l in out["libraries"])):
    sys.exit(f"it can't find its own libraries: {out['libraries']}")
print(run(inside))

# What the README shows is what it says.
readme = read("README.md").decode().replace("\r\n", "\n")
examples = re.findall(r"```console\n\$ inside (.+)\n([^`]+)```", readme)
for args, shown in examples:
    args = args.split()
    said = run(*args, cwd=top if os.path.exists(args[0]) else "fixtures").splitlines()
    for line in shown.splitlines():
        if line != "..." and line not in said:
            sys.exit(f"inside {args} doesn't say what the README shows: {line!r}")
if len(examples) != 2:
    sys.exit("the README's examples are gone")

# Names with a space and an accent, and what it should refuse.
with tempfile.TemporaryDirectory() as folder:
    odd = os.path.join(folder, "caf\u00e9 two.bin")
    with open(odd, "wb") as f:
        f.write(read("fixtures/linux"))
    if not run(odd).startswith("caf\u00e9 two.bin "):
        sys.exit("it can't read a name with an accent")
    for bad in [os.path.join(folder, "nowhere"), folder, "README.md"]:
        if not run(bad, code=1).startswith("inside: "):
            sys.exit(f"no reason given for {bad}")
run(code=2)
run("--nonsense", code=2)


def on_a_terminal():
    """What it writes to a terminal, on a Mac or Linux."""
    import fcntl, pty, struct, termios

    ours, its = pty.openpty()
    fcntl.ioctl(its, termios.TIOCSWINSZ, struct.pack("HHHH", 50, 90, 0, 0))
    child = subprocess.Popen([inside, "fixtures/packed.exe"], stdout=its, env=env)
    os.close(its)
    text = b""
    try:
        while more := os.read(ours, 65536):
            text += more
    except OSError:
        pass  # how Linux says that it's over
    if child.wait() or b"\x1b[" not in text:
        sys.exit("no colours on a terminal")
    return re.sub(r"\x1b\[[0-9;]*m", "", text.decode())


def on_a_console():
    """What a new Windows console shows, with codes for colours off, as they are at first."""
    import ctypes, msvcrt
    from ctypes import wintypes

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateFileW.restype = wintypes.HANDLE
    kernel.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    kernel.FreeConsole()
    if not kernel.AllocConsole():
        sys.exit("no console to try it on")
    screen = kernel.CreateFileW("CONOUT$", 0xC0000000, 3, None, 3, 0, None)
    handle = wintypes.HANDLE(screen)
    kernel.SetConsoleScreenBufferSize(handle, wintypes._COORD(120, 200))
    if not kernel.SetConsoleMode(handle, 3):
        sys.exit("the console can't be set up")
    subprocess.run([inside, "fixtures/packed.exe"], stdout=msvcrt.open_osfhandle(screen, 0), env=env, check=True)
    size, start, got = 120 * 200, wintypes._COORD(0, 0), wintypes.DWORD()
    text, colours = ctypes.create_unicode_buffer(size + 1), (wintypes.WORD * size)()
    kernel.ReadConsoleOutputCharacterW(handle, text, size, start, ctypes.byref(got))
    kernel.ReadConsoleOutputAttribute(handle, colours, size, start, ctypes.byref(got))
    if len(set(colours)) < 3:
        sys.exit("no colours on the console")
    return "\n".join(text[i:i + 120].rstrip() for i in range(0, size, 120)).rstrip()


shown = on_a_console() if sys.platform == "win32" else on_a_terminal()
print(shown)
if "[0m" in shown or "\u25a0 Packed" not in shown:
    sys.exit("it doesn't look right on a terminal")
print("Smoke test passed.")
