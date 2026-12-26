# Contributing to inside

`inside` does one thing: it shows what's in a program and what could go. It should stay small and quick.

## What fits

- Fixes, above all for sizes that don't match what `readelf`, `nm` or `llvm-readobj` say.
- Parts it calls unexplained and that you can explain.
- Libraries that sign their name in a file, and names it doesn't make readable yet.

Running, changing or taking apart programs is out of scope. Never guess: what the file doesn't say, the screen doesn't either.

## Setup

You need Linux on x86-64, Clang 16 or newer, and Blood 0.0.23. `blood guide` explains the language.

- `model.blood`: what a program is made of, the same for every system.
- `elf.blood`, `pe.blood`, `macho.blood`: read programs for Linux, Windows and Macs.
- `contents.blood`, `files.blood`: files, copies and empty stretches in the data.
- `traces.blood`: libraries, crates, modules and tools that the file names.
- `libraries.blood`: what it loads, and what's missing here.
- `names.blood`: makes names readable.
- `summary.blood`: puts it all together, and says what a file is when it isn't a program.
- `screen.blood`, `map.blood`, `compare.blood`, `json.blood`: what you see.
- `main.blood`: the command.

## The checks

```sh
blood check
blood lint
blood test
blood build --release -o inside
python3 .github/against-tools.py ./inside fixtures/linux* fixtures/mac* fixtures/windows.exe
```

The last one needs `readelf`, `nm`, `strip` and LLVM's tools, and compares every section and function with what they say. Give it programs of your own too.

`fixtures/make.sh` makes the small programs that the tests read, from `fixtures/src/tiny.c`.

## Pull requests

Say what changed and why, and add a test when behaviour changes. **Never attach somebody else's program.** Make a small one that shows the same thing.
