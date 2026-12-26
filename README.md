# inside

Shows what's inside a program, and what could go.

<p align="center">
  <a href="https://blood-lang.org"><picture><source media="(prefers-color-scheme: dark)" srcset="https://shieldcn.dev/badge/written%20in-Blood-F81D3B.svg?variant=secondary&amp;size=sm&amp;font=geist&amp;mode=dark"><img alt="Written in Blood" src="https://shieldcn.dev/badge/written%20in-Blood-F81D3B.svg?variant=secondary&amp;size=sm&amp;font=geist&amp;mode=light"></picture></a>
  <a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="https://shieldcn.dev/badge/license-MIT-71717A.svg?variant=secondary&amp;size=sm&amp;font=geist&amp;mode=dark"><img alt="MIT license" src="https://shieldcn.dev/badge/license-MIT-71717A.svg?variant=secondary&amp;size=sm&amp;font=geist&amp;mode=light"></picture></a>
</p>

<p align="center"><img alt="inside looking at rustup: a map of its 21.3 MB, two cryptography libraries in its code, and 2.7 MB of names that could go" src=".github/screenshot.png" width="756"></p>

That is `rustup`, as downloaded. It holds two whole cryptography libraries, AWS-LC and OpenSSL, and each brings about 680 KB of code just for AES-GCM on processors with AVX-512.

`inside` reads programs and libraries for Linux, Windows and Macs, on any of them it's built for. On the map:

- a bigger box takes more of the file;
- red could go, and the program would still run.

Every byte is counted once, and the parts add up to the size of the file. What it can't explain, it calls unexplained.

It is free, it runs on your machine, and it only reads. It never runs or changes the file, and never uses the network.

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
- **Packed programs** hide what's inside until they run.

## Speed

On a 12-core desktop that was busy with other work, with the file already in memory:

| Program | Size | Time |
|---|---|---|
| Chrome | 307 MB | 70 ms |
| Bun | 159 MB | 25 ms |
| rustup | 21 MB | 14 ms |
| bash | 1.6 MB | 2 ms |

## Build it yourself

It is written in [Blood](https://blood-lang.org), a language in early pre-alpha. You need Blood 0.0.23 and Clang 16 or newer.

```sh
blood test
blood build --release -o inside
install -Dm755 inside ~/.local/bin/inside
```

It has only been built and run on Linux so far.

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md) for what fits and the checks to run. Report suspected vulnerabilities as [SECURITY.md](SECURITY.md) describes, not in a public issue.

## Licence

[MIT](LICENSE).
