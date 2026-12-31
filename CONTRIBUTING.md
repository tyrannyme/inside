# Contributing to inside

`inside` does one thing: it shows what's in a program and what could go. It should stay small and quick.

## What fits

- Fixes, above all for sizes that don't match what `readelf`, `nm` or `llvm-readobj` say.
- Parts it calls unexplained and that you can explain.
- Libraries that sign their name in a file, and names it doesn't make readable yet.

Running, changing or taking apart programs is out of scope, and so is using the network. What the file doesn't say, the screen doesn't either. The one exception is what looks packed: that is measured, and the screen calls what follows from it a guess. For anything large, open an issue first.

## Setup

You need Linux on x86-64 or a Mac with Apple silicon, Clang 16 or newer, Python 3 for the checks, and Blood 0.0.28. `.github/install-blood.sh` installs that version of Blood with its own installer. `blood guide` explains the language.

- `model.blood`: what a program is made of, the same for every system.
- `elf.blood`, `pe.blood`, `macho.blood`: read programs for Linux, Windows and Macs.
- `resources.blood`: icons, imports and everything else a Windows header points to.
- `packed.blood`: tells packed bytes from code.
- `contents.blood`, `files.blood`: files, copies and empty stretches in the data.
- `traces.blood`: libraries, crates, modules and tools that the file names.
- `libraries.blood`: what it loads, and what's missing here.
- `names.blood`: makes names readable.
- `summary.blood`: puts it all together, and says what a file is when it isn't a program.
- `screen.blood`, `map.blood`, `compare.blood`, `json.blood`: what you see.
- `main.blood`: the command.
- `inside_tests.blood`: the tests.

## The checks

CI runs these on Linux. On a Mac it runs the tests, the build and the smoke test:

```sh
blood check
blood lint
blood test
blood build --release -o inside
python3 .github/smoke-test.py ./inside
python3 .github/against-tools.py ./inside fixtures/linux* fixtures/mac* fixtures/*.exe fixtures/*.dll
```

The smoke test reads the small programs in `fixtures`, `inside` itself, and things that aren't programs. It also checks that the examples in the README are what `inside` really says, and how it looks on a terminal.

The last one needs `readelf`, `nm`, `strip` and LLVM's tools, and compares every section and function with what they say. Give it programs of your own too.

`fixtures/make.sh` makes the small programs that the tests read, from `fixtures/src`. `fixtures/make-packed.py` writes the ones that no linker makes.

### Windows

Blood's Windows version is still experimental, so CI builds `inside.exe` in two steps. On Linux, Blood writes the program as LLVM code for Windows:

```sh
BLOOD_CPU=generic blood build --release --emit ir --target x86_64-pc-windows-msvc -o ir
```

Then on Windows, in Git Bash, with Clang and Microsoft's C++ build tools:

```sh
.github/build-windows.sh ir
python .github/smoke-test.py ./inside.exe
```

The unit tests don't run on Windows, only the smoke test.

## Pull requests

Say what changed and why, and add a test when behaviour changes. **Never attach somebody else's program.** Make a small one that shows the same thing.

## Releases

Set the version in `package.blood` and `main.blood`, commit, and push a matching tag such as `v0.1.0`. GitHub Actions builds and tries the program on Linux and Windows and publishes both, or neither if one fails. The files for both kinds of Mac are added once they are built and tried too. When GitHub has no Mac free, the workflow asks again by itself.

## Security

Do not open a public issue for a vulnerability. See [SECURITY.md](SECURITY.md).

## Licence

By contributing, you agree that your contributions are licensed under the [MIT licence](LICENSE).
