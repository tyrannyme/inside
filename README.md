<p align="center"><img alt="inside reveals a program's contents as coloured boxes, with removable parts in red." src=".github/banner.png" width="1280"></p>

# inside

Shows what's inside a program, and what could go.

<p align="center">
  <a href="https://github.com/tyrannyme/inside/actions/workflows/ci.yml"><picture><source media="(prefers-color-scheme: dark)" srcset="https://shieldcn.dev/github/tyrannyme/inside/ci.svg?variant=outline&amp;size=sm&amp;font=geist&amp;mode=dark"><img alt="CI status" src="https://shieldcn.dev/github/tyrannyme/inside/ci.svg?variant=outline&amp;size=sm&amp;font=geist&amp;mode=light"></picture></a>
  <a href="https://blood-lang.org"><picture><source media="(prefers-color-scheme: dark)" srcset="https://shieldcn.dev/badge/written%20in-Blood-F81D3B.svg?variant=secondary&amp;size=sm&amp;font=geist&amp;mode=dark"><img alt="Written in Blood" src="https://shieldcn.dev/badge/written%20in-Blood-F81D3B.svg?variant=secondary&amp;size=sm&amp;font=geist&amp;mode=light"></picture></a>
  <a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="https://shieldcn.dev/badge/license-MIT-71717A.svg?variant=secondary&amp;size=sm&amp;font=geist&amp;mode=dark"><img alt="MIT license" src="https://shieldcn.dev/badge/license-MIT-71717A.svg?variant=secondary&amp;size=sm&amp;font=geist&amp;mode=light"></picture></a>
</p>

<p align="center"><img alt="inside looking at rustup: a map of its 21.3 MB, two cryptography libraries in its code, and 2.7 MB of names that could go" src=".github/screenshot.png" width="756"></p>

That is `rustup`, as downloaded. It holds two whole cryptography libraries, AWS-LC and OpenSSL, and each brings about 680 KB of code just for AES-GCM on processors with AVX-512.

`inside` reads programs and libraries for Linux, Windows and Macs, on any of the three. On the map:

- a bigger box takes more of the file;
- red could go, and the program would still run.

Every byte is counted once, and the parts add up to the size of the file. What it can't explain, it calls unexplained.

It is free, it runs on your machine, and it only reads. It never runs or changes the file, and never uses the network.

## Install

**Linux** on x86-64, with glibc 2.34 or newer (Ubuntu 22.04, Debian 12, Fedora 35 and later):

```sh
curl -fsSLO https://github.com/tyrannyme/inside/releases/latest/download/inside-linux-x86_64.tar.gz
tar -xzf inside-linux-x86_64.tar.gz
install -Dm755 inside-linux-x86_64/inside ~/.local/bin/inside
```

**Mac**, with Apple silicon or Intel, on macOS 15 or newer:

```sh
curl -fsSLO https://github.com/tyrannyme/inside/releases/latest/download/inside-macos-$(uname -m).tar.gz
tar -xzf inside-macos-$(uname -m).tar.gz
mkdir -p ~/.local/bin && cp inside-macos-$(uname -m)/inside ~/.local/bin/
```

If your terminal then can't find `inside`, add `export PATH="$HOME/.local/bin:$PATH"` to `~/.zshrc` and open a new one.

**Windows** 10 or 11, 64-bit, in PowerShell:

```powershell
curl.exe -fsSLO https://github.com/tyrannyme/inside/releases/latest/download/inside-windows-x86_64.zip
Expand-Archive inside-windows-x86_64.zip .
Copy-Item inside-windows-x86_64\inside.exe $env:LOCALAPPDATA\Microsoft\WindowsApps
```

The last line uses a folder where Windows already looks for programs. Any other folder on your `PATH` works too.

`inside` isn't signed, so your system can't tell who made it. The commands above normally run without a warning. If you download it with a browser instead, macOS and Windows may block it. To allow it, run one of these on the unpacked program:

- Mac: `xattr -d com.apple.quarantine inside`
- Windows: `Unblock-File inside.exe`

## Use

| Command | Shows |
|---|---|
| `inside program` | where its size goes, what it loads, what could go |
| `inside old new` | what grew, shrank and is new between two builds |
| `inside --all program` | every function, not only the biggest |
| `inside --json program` | the same for scripts, for one program or two |

In a pipe, or with `NO_COLOR` set, it leaves out the colours and the map. It ends with 1 if it can't read a file, and 2 if it doesn't understand the command. A KB is 1000 bytes.

## Two builds

```console
$ inside linux linux-newer
linux → linux-newer
23.3 KB → 23.6 KB   +304 B (+1.3%)

  Code             217 B  →    267 B       +50 B
  Data           18.0 KB  →  18.0 KB        same
  Files inside     512 B  →    512 B        same
  Loading          442 B  →    442 B        same
  Names            375 B  →    409 B       +34 B
  Debug info      1.1 KB  →   1.3 KB      +227 B
  Build notes       64 B  →     64 B        same
  Headers         2.6 KB  →   2.6 KB        same
  Empty             36 B  →     29 B        -7 B

Grew  +34 B
      +34 B  start                                                 25 B → 59 B

New  +15 B
      +15 B  brand_new
```

Functions are matched by name, even where the compiler adds a different number to the name in each build. In files without names it compares sections, and the versions of what is built in.

## Packed programs, and what they carry

This is a small Windows program in one section, which calls all of itself code:

```console
$ inside fixtures/packed.exe
packed.exe                                               14.8 KB (14,848 bytes)
Windows program, x86-64, 64-bit (PE)
39% of it is packed, so what it does is out of sight. Nothing here could go.

■ Code           3.0 KB   20%  the instructions it runs      .stub
■ Packed         5.8 KB   39%  compressed or encrypted       .stub
■ Resources      5.2 KB   35%  what it carries along         2 icons LEVELS …
...
Resources
    4.2 KB  28%  2 icons  48×48 PNG, 16×16
     300 B   2%  LEVELS
      92 B   1%  version  1.2.3.4
      76 B   1%  manifest  asks to run as administrator
      34 B  <1%  icon list

Packed                                                                 measured
    5.8 KB  39%  7.96 of 8 bits in each byte, in .stub
  Not in the file, but 32.8 KB in memory: .text, .data
  Its other code has 6.91. The edges of each piece are close, not exact.
  Guess: the program is in there, and unpacks itself when it starts.
```

What the file says about a place counts for more than the section around it. That goes for everything a Windows header points to, for tables between instructions in Linux and Mac programs, and for the encrypted part of an App Store program.

Packed bytes are found by measuring. Compressed bytes use all values equally often, which instructions never do.

## What it finds

- **Functions**, with C++, Rust and Blood names made readable. From C++ names it leaves out the parameters.
- **What it's made of**: some common libraries, Rust crates, Go modules, compilers, and home folders of whoever built it. These are often still there after stripping. It only knows the libraries that sign their name in a way it recognises, so a missing one can still be in there.
- **Whole files** in the data: pictures, sounds, archives, databases, WebAssembly and other programs.
- **What it loads**, and what's missing on this machine. That last part is only for Linux programs, on Linux.
- **What could go**: debug information, names, build notes, copies of the same data, long runs of zeros, empty space, and code for other processors.

"Rebuild" means no tool can take it out afterwards. Without its names, a program still runs, but its crash reports are harder to read.

## What it can't know

- **Sizes of functions on Windows and Macs** aren't always in the file. There a function is taken to reach to the next one. Sizes of single pieces of data aren't in there at all, so they're left out.
- **Stripped programs** often have no names left. It says so, and shows the rest.
- **Packed programs** hide what's inside until they run. It says how much is packed, not what's in there.
- **Compressed data** isn't pointed out in the data of an ordinary program. Tables for encryption and checksums look the same, and most programs have some. The same goes for .NET, which keeps such tables among its code.
- **Weak packing**, such as LZ4, can look like code. In a big program, a packed stretch smaller than about a hundredth of the code can be missed.

## Speed

On a 12-core desktop that was busy with other work, with the file already in memory:

| Program | Size | Time |
|---|---|---|
| Chrome | 307 MB | 70 ms |
| Bun | 159 MB | 25 ms |
| rustup | 21 MB | 14 ms |
| bash | 1.6 MB | 2 ms |

## Build it yourself

It is written in [Blood](https://blood-lang.org), a language in early pre-alpha. You need Blood 0.0.28 and Clang 16 or newer.

```sh
git clone https://github.com/tyrannyme/inside.git
cd inside
blood test
blood build --release -o inside
```

That works on Linux and Macs. Blood's Windows version is still experimental, so `inside.exe` starts on Linux and is finished on Windows: see [CONTRIBUTING.md](CONTRIBUTING.md#windows).

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md) for what fits and the checks to run. Report suspected vulnerabilities as [SECURITY.md](SECURITY.md) describes, not in a public issue.

## Licence

[MIT](LICENSE).
