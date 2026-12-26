#!/usr/bin/env bash
# Run as the build user: build-linux.sh <source-tree> <name> [targets...]
# Copies the source to ~/<name>/src (native disk, much faster than /mnt/c) and builds in ~/<name>/build.
set -euo pipefail
SRC="$1"; W="$HOME/$2"; shift 2
mkdir -p "$W/src"
# Identical relative paths let ccache share unchanged files between Bitcoin Core and Qilvano Core.
export CCACHE_BASEDIR="$W" CCACHE_NOHASHDIR=1
tar -C "$SRC" --exclude=.git -cf - . | tar -C "$W/src" --skip-old-files -xf - 2>/dev/null || true
{ diff -rq "$SRC" "$W/src" || true; } | sed -n 's/^Files \(.*\) and \(.*\) differ$/\1\t\2/p' |
  while IFS=$'\t' read -r a b; do cp "$a" "$b"; done
diff -rq "$SRC" "$W/src" && echo "source identical"
cmake -S "$W/src" -B "$W/build" -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DENABLE_IPC=OFF -DBUILD_GUI="${GUI:-ON}" -DBUILD_TESTS=ON -DINSTALL_MAN=OFF
cmake --build "$W/build" -j "${JOBS:-2}" ${@:+--target "$@"}
