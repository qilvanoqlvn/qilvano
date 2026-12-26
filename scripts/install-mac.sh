#!/bin/bash
# Build Qilvano Wallet on a Mac (Intel or Apple Silicon): bash install-mac.sh
# Everything goes to ~/qilvano, plus a launcher on the Desktop. No sudo, no Homebrew, no security setting changed.
# Build tools and libraries come from their official sites and are checked against fixed SHA-256 hashes.
# If it stops, run it again: finished parts are kept.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; W="$HOME/qilvano"; T="$W/buildtools"; J="$(sysctl -n hw.ncpu 2>/dev/null || echo 2)"
stop() { echo; echo "STOPPED: $*"; exit 1; }

[ "$(uname)" = Darwin ] || stop "this script is for macOS."
V="$(sw_vers -productVersion)"
echo "Mac $(uname -m), macOS $V, $J cores"
[ "${V%%.*}" -ge 14 ] || stop "macOS 14 (Sonoma) or later is needed. Nothing was installed."
xcode-select -p >/dev/null 2>&1 || stop "first run: xcode-select --install   then run this script again."
C="$(clang --version | sed -n 's/^Apple clang version \([0-9]*\).*/\1/p')"
[ "${C:-0}" -ge 16 ] || stop "Apple's tools are too old (clang ${C:-unknown}, 16 is needed). Update them in Settings > Software Update."
case "$W" in *" "*) stop "the home folder name contains a space, the build would fail." ;; esac
FREE=$(df -g "$HOME" | awk 'NR==2 {print $4}')
[ "$FREE" -ge 15 ] || stop "15 GB of free space is needed (here: $FREE GB)."
if pgrep -x qilvano-qt >/dev/null; then stop "close Qilvano Wallet first."; fi
caffeinate -i -w $$ &

fetch() { # url sha256 file
  if [ ! -f "$T/$3" ]; then curl -fL --retry 3 -o "$T/$3.part" "$1"; mv "$T/$3.part" "$T/$3"; fi
  echo "$2  $T/$3" | shasum -a 256 -c - >/dev/null || { rm -f "$T/$3"; stop "file refused, wrong checksum: $3"; }
}
echo "1/4 Tools"
mkdir -p "$T/bin" "$W/src"
fetch https://github.com/Kitware/CMake/releases/download/v4.5.2/cmake-4.5.2-macos-universal.tar.gz 55d0cc30ab949dfa074a84cce5b90b45554ed035e032cd6470bc8dae09e86778 cmake.tar.gz
fetch https://github.com/ninja-build/ninja/releases/download/v1.13.2/ninja-mac.zip c99048673aa765960a99cf10c6ddb9f1fad506099ff0a0e137ad8960a88f321b ninja.zip
fetch https://ftp.gnu.org/gnu/make/make-4.4.1.tar.gz dd16fb1d67bfab79a72f5e8390735c49e3e8e70b4945a15ab1f81ddb78658fb3 make.tar.gz
CM="$T/cmake-4.5.2-macos-universal/CMake.app/Contents/bin"
[ -x "$CM/cmake" ] || tar -xzf "$T/cmake.tar.gz" -C "$T"
[ -x "$T/bin/ninja" ] || unzip -qo "$T/ninja.zip" -d "$T/bin"
if [ ! -x "$T/bin/gmake" ]; then
  tar -xzf "$T/make.tar.gz" -C "$T"
  (cd "$T/make-4.4.1" && ./configure --disable-nls >configure.log 2>&1 && ./build.sh >build.log 2>&1) || stop "GNU make did not build, see $T/make-4.4.1/build.log"
  cp "$T/make-4.4.1/make" "$T/bin/gmake"
fi
export PATH="$T/bin:$CM:$PATH"

echo "2/4 Libraries (the longest part, keep the Mac plugged in)"
cp -Rp "$ROOT/qilvano-core/." "$W/src/"
gmake -C "$W/src/depends" -j"$J" NO_IPC=1 NO_ZMQ=1 NO_USDT=1
TC="$(ls -t "$W"/src/depends/*-apple-darwin*/toolchain.cmake | head -1)"

echo "3/4 Qilvano"
cmake -S "$W/src" -B "$W/build" -G Ninja --toolchain "$TC" -DBUILD_GUI=ON -DBUILD_TESTS=OFF -DINSTALL_MAN=OFF
cmake --build "$W/build" --target bitcoind bitcoin-cli bitcoin-qt
for p in qilvanod qilvano-cli; do "$W/build/bin/$p" -testnet -version | head -1; done
[ -x "$W/build/bin/qilvano-qt" ] || stop "the wallet was not built."

echo "4/4 Launcher"
mkdir -p "$W/tools"
cp -R "$ROOT/scripts" "$ROOT/apps" "$W/tools/"
L="$HOME/Desktop/Qilvano Wallet.command"
# $HOME must be expanded when the launcher runs, not now.
# shellcheck disable=SC2016
printf '#!/bin/bash\necho "Keep this window open."\nexec bash "$HOME/qilvano/tools/scripts/qilvano.sh" wallet\n' > "$L"
chmod +x "$L"
echo; echo "DONE. Double-click \"Qilvano Wallet\" on the Desktop."
echo "Address of this Mac on the Wi-Fi: $(ipconfig getifaddr en0 || ipconfig getifaddr en1 || echo unknown)"
