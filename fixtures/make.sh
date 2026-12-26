#!/bin/sh
# Makes the small programs that the tests look into, for all three systems. Needs clang, lld and LLVM's tools.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d)
cd "$work"
cp "$here/src/tiny.c" .

python3 - <<'PY'
import random, struct, zlib
noise = random.Random(1).randbytes(3000)
open("first.bin", "wb").write(noise)
open("second.bin", "wb").write(noise)
def chunk(kind, data): return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
rows = b"".join(b"\0" + random.Random(y).randbytes(36) for y in range(12))
png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 12, 12, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")
open("picture.bin", "wb").write(png)
PY

flags="-O1 -ffreestanding -fno-stack-protector -g -fdebug-compilation-dir=. -Wno-everything"

# Linux: with everything, a newer build of it, one without names, and one for an old kind of processor.
echo 'int from_library(int n) { return n; }' > lib.c
clang --target=x86_64-linux-gnu $flags -fPIC -shared -nostdlib -fuse-ld=lld -Wl,-soname,libnothere.so.1 lib.c -o libnothere.so
for build in linux linux-newer; do
  extra=; [ $build = linux-newer ] && extra=-DNEWER
  clang --target=x86_64-linux-gnu $flags $extra -nostdlib -no-pie -fuse-ld=lld -Wl,-e,start,--build-id=none,-rpath,'$ORIGIN/lib',--dynamic-linker,/lib64/ld-linux-x86-64.so.2 tiny.c libnothere.so -o "$here/$build"
done
llvm-strip "$here/linux" -o "$here/linux-stripped"
clang --target=powerpc-linux-gnu $flags -nostdlib -static -fuse-ld=lld -Wl,-e,start,--build-id=none tiny.c lib.c -o "$here/linux-ppc32"

# Windows
printf 'LIBRARY nothere.dll\nEXPORTS\nfrom_library\n' > nothere.def
llvm-dlltool -m i386:x86-64 -d nothere.def -l nothere.lib
clang --target=x86_64-pc-windows-gnu $flags -c tiny.c -o tiny.obj
ld.lld -m i386pep -e start --subsystem console --no-insert-timestamp tiny.obj nothere.lib -o "$here/windows.exe"

# Mac: each kind of processor, and both in one file.
cat > libSystem.tbd <<'TBD'
--- !tapi-tbd
tbd-version: 4
targets: [ x86_64-macos, arm64-macos ]
install-name: '/usr/lib/libSystem.B.dylib'
exports:
  - targets: [ x86_64-macos, arm64-macos ]
    symbols: [ dyld_stub_binder, _from_library ]
...
TBD
for cpu in arm64 x86_64; do
  clang --target=$cpu-apple-macos13 $flags -c tiny.c -o tiny-$cpu.o
  ld64.lld -arch $cpu -platform_version macos 13.0 13.0 -oso_prefix "$work/" -e _start tiny-$cpu.o libSystem.tbd -o mac-$cpu
done
cp mac-arm64 "$here/mac"
cp "$here/src/tables.s" tables.S
clang --target=arm64-apple-macos13 -c tables.S -o tables-mac.o
ld64.lld -arch arm64 -platform_version macos 13.0 13.0 -e _start tables-mac.o libSystem.tbd -o "$here/mac-tables"
clang --target=aarch64-linux-gnu -c tables.S -o tables.o
ld.lld -e start tables.o -o "$here/linux-tables"

# Packed ones, which no linker makes.
python3 "$here/make-packed.py" "$here"

llvm-lipo -create mac-arm64 mac-x86_64 -output "$here/mac-universal"
ls -l "$here"
