#!/usr/bin/env bash
# Cross-compile Qilvano Wallet for 64-bit Windows on Ubuntu 24.04 and make its installer: build.sh <work-dir> [output.exe]
# Needs g++-mingw-w64-x86-64-posix, nsis, cmake, ninja-build, bison, python3, curl, xz-utils and patch.
set -euo pipefail
export TZ=UTC # file dates in the packages must not depend on the place of the build
W="$1"; ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; J="${JOBS:-3}"; V=32.1.0; OUT="${2:-$W/Qilvano-Wallet-Setup.exe}"
mkdir -p "$W/src" "$W/bin"
tar -C "$ROOT/qilvano-core" --exclude=.git -cf - . | tar -C "$W/src" -xf -
make -C "$W/src/depends" -j"$J" HOST=x86_64-w64-mingw32 NO_ZMQ=1 NO_USDT=1
cmake -S "$W/src" -B "$W/build" -G Ninja --toolchain "$W/src/depends/x86_64-w64-mingw32/toolchain.cmake" \
  -DBUILD_GUI=ON -DBUILD_TESTS="${TESTS:-OFF}" -DINSTALL_MAN=OFF
cmake --build "$W/build" -j "$J" --target bitcoind bitcoin-cli bitcoin-qt
for p in qilvanod qilvano-cli qilvano-qt; do x86_64-w64-mingw32-strip -o "$W/bin/$p.exe" "$W/build/bin/$p.exe"; done
makensis -V2 -INPUTCHARSET UTF8 "-DBIN=$W/bin" "-DROOT=$ROOT" "-DVERSION=$V" "-DOUT=$OUT" "$ROOT/packaging/windows/qilvano.nsi"
ls -l "$OUT"; sha256sum "$OUT"
