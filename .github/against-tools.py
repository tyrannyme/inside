#!/usr/bin/env python3
"""Compares what inside says with what readelf, nm, strip and llvm-readobj say about real files.

    .github/against-tools.py ./inside /usr/bin/git /usr/lib64/libssl.so.3 ...

Prints every difference, and exits with 1 if there is one. A tool that isn't installed is left out.
"""
import json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor


def run(*cmd):
    return subprocess.run(cmd, capture_output=True, text=True, errors="replace").stdout


def elf(path, out, say):
    listed = {}
    for line in run("readelf", "-SW", path).splitlines():
        m = re.match(r"\s*\[\s*\d+\]\s+(\S+)\s+(\S+)\s+[0-9a-f]+ ([0-9a-f]+) ([0-9a-f]+) ", line)
        if m and m[2] not in ("NOBITS", "NULL") and int(m[4], 16):
            listed[int(m[3], 16)] = (m[1], int(m[4], 16))
    named = [p for p in out["parts"] if p["kind"] not in ("embedded", "headers", "padding", "unexplained", "added")]
    for at, (name, size) in listed.items():
        # Files found inside a section cut it into pieces.
        mine = sum(p["size"] for p in out["parts"] if at <= p["at"] < at + size)
        if mine != size:
            say(f"section {name}: {mine}, readelf says {size}")
    for p in named:
        if p["name"] and not any(at <= p["at"] and p["at"] + p["size"] <= at + size for at, (_, size) in listed.items()):
            say(f"a part readelf doesn't have: {p}")
    wanted = re.findall(r"\(NEEDED\).*\[(.*)\]", run("readelf", "-dW", path))
    if wanted != [l["name"] for l in out["libraries"]]:
        say(f"libraries: {[l['name'] for l in out['libraries']]}, readelf says {wanted}")

    if not out["stripped"]:
        theirs = {}
        for line in run("nm", "-S", "--defined-only", path).splitlines():
            f = line.split()
            if len(f) == 4 and f[2] in "tTwWiuVv" and int(f[1], 16):
                theirs.setdefault(int(f[0], 16), set()).add(int(f[1], 16))
        for s in out["functions"]:
            if s["address"] in theirs and s["size"] not in theirs[s["address"]]:
                say(f"function {s['name']}: {s['size']}, nm says {theirs[s['address']]}")
            if s["name"] and s["address"] not in theirs:
                say(f"function {s['name']} isn't in nm's list")
        mine = {s["address"] for s in out["functions"]}
        lost = [a for a in theirs if a not in mine and a not in {s["address"] for s in out["data"]}]
        if lost:
            say(f"{len(lost)} functions that nm lists are missing, such as {lost[0]:x}")

    # What strip really saves. It also drops the lines for what it took out from the list of sections.
    saves = sum(c["saves"] for c in out["could_go"] if c["how"].startswith("strip"))
    if saves and not any(p["kind"] == "added" for p in out["parts"]):
        with tempfile.NamedTemporaryFile() as t:
            if subprocess.run(["strip", "-o", t.name, path], capture_output=True).returncode == 0:
                real = out["size"] - os.path.getsize(t.name)
                if abs(real - saves) > 8192 + saves // 50:
                    say(f"strip saves {real}, not {saves}")


def other(path, out, say):
    text = run("llvm-readobj", "--sections", "--needed-libs", path)
    if out["machine"].endswith("processors"):
        return
    wide = out["format"] == "PE"
    for block in text.split("Section {")[1:]:
        name = re.search(r"Name: (\S+)", block)[1]
        size = re.search(r"RawDataSize: (\d+)" if wide else r"\n\s+Size: (0x[0-9A-Fa-f]+)", block)
        at = re.search(r"PointerToRawData: (0x[0-9A-Fa-f]+)" if wide else r"Offset: (\d+)", block)
        size, at = int(size[1], 0), int(at[1], 0)
        if not size or not at or re.search(r"Type: ZeroFill|Type: ThreadLocalZeroFill|Type: GBZeroFill", block):
            continue
        mine = sum(p["size"] for p in out["parts"] if at <= p["at"] < at + size)
        if mine != size:
            say(f"section {name}: {mine}, llvm-readobj says {size}")
    if "NeededLibraries [" in text:
        theirs = sorted(l.strip() for l in text.split("NeededLibraries [")[1].split("]")[0].splitlines() if l.strip())
        mine = sorted(l["name"] for l in out["libraries"] if not (wide and l["optional"]))
        # It also lists a Mac library's own name.
        if not wide and out["what"] == "library":
            theirs = [t for t in theirs if t in mine]
        if theirs != mine and [t.lower() for t in theirs] != [m.lower() for m in mine]:
            say(f"libraries: {mine}, llvm-readobj says {theirs}")


def check(inside, path):
    wrong = []
    done = subprocess.run([inside, "--json", "--all", path], capture_output=True)
    if done.returncode not in (0, 1):
        return [f"{path}: ended with {done.returncode}: {done.stderr[:200]}"]
    if done.returncode == 1:
        return []
    out = json.loads(done.stdout)
    at = 0
    for p in out["parts"]:
        if p["at"] != at:
            wrong.append(f"a part starts at {p['at']}, not {at}")
        at += p["size"]
    if at != os.path.getsize(path):
        wrong.append(f"the parts are {at} bytes, the file is {os.path.getsize(path)}")
    if out["format"] == "ELF":
        elf(path, out, wrong.append)
    elif shutil.which("llvm-readobj"):
        other(path, out, wrong.append)
    return [f"{path}: {w}" for w in wrong]


def main():
    inside, paths = sys.argv[1], sys.argv[2:]
    with ThreadPoolExecutor(8) as pool:
        wrong = [w for ws in pool.map(lambda p: check(inside, p), paths) for w in ws]
    print("\n".join(wrong + [f"{len(paths)} files, {len(wrong)} differences"]))
    sys.exit(1 if wrong else 0)


main()
