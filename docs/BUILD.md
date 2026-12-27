# Building Qilvano Core

Tested on Windows 11 with WSL2 and Ubuntu 24.04 (GCC 13.3, CMake 3.28), 4 GB available to WSL. About 10 minutes for Qilvano Core on a 2-core laptop.

1. In PowerShell: `wsl --install --no-distribution`, restart, then `wsl --install -d Ubuntu-24.04 --no-launch`.
2. Install the tools: `wsl -d Ubuntu-24.04 -u root -- bash scripts/setup-ubuntu.sh`. This also creates the unprivileged user `qilvano`.
3. Build: `wsl -d Ubuntu-24.04 -u qilvano -- bash scripts/build-linux.sh qilvano-core qilvano bitcoind bitcoin-cli bitcoin-qt`.

Run these from the project folder. Programs are in `/home/qilvano/qilvano/build/bin`: `qilvanod`, `qilvano-cli` and `qilvano-qt` (the wallet). The CMake targets keep their upstream names.

A native Windows build with MinGW was tried first and failed: Smart App Control blocked `ranlib.exe`. Do not disable that protection for this.

## Upstream functional tests

`scripts/functional-tests.sh --extended` builds a separate test-only copy in `~/qilvano-functional` and runs Bitcoin Core's functional tests on it. Never install or distribute that copy: its reward and network protections differ. Details: `TEST_REPORT.md`.

## Memory checks and fuzzing

`scripts/security-tests.sh asan` runs the unit suites with memory and undefined-behaviour checks, `scripts/security-tests.sh tsan` with thread checks. `scripts/security-tests.sh fuzz [SECONDS] [TARGET...]` feeds random data to the fuzz targets. All need `clang` and work in `~/qilvano-security`. The fuzz program accepts fake proof of work: use it for nothing else.

To run `script_assets_tests`, set `DIR_UNIT_TEST_DATA` to a folder that holds `script_assets_test.json` from the `bitcoin-core/qa-assets` repository. Without it, the suite is skipped.

## White paper

`python tools/build_whitepaper.py page.html` checks the figures and makes a printable page. Print it to PDF with a browser, then run `python tools/clean_pdf.py page.pdf docs/Qilvano-whitepaper.pdf` to remove the program names and time of day.

## Windows version (WSL)

`packaging/wsl/build.sh <work-dir> <bin-dir>` makes `Qilvano-Windows.wsl`, a small Ubuntu with the wallet, on Linux with KVM. `<work-dir>` holds the official Ubuntu 24.04 minimal cloud image. Windows opens the file with its own WSL, so no unsigned Windows program is involved.

## Windows program

`packaging/windows/build.sh <work-dir>` cross-compiles Qilvano Wallet on Ubuntu 24.04 and makes a per-user installer. It needs `g++-mingw-w64-x86-64-posix nsis bison ninja-build pkgconf python3 xz-utils curl patch`. The installer is unsigned: Windows shows a warning, and Smart App Control may block it. Do not disable that protection. The program is tested under Wine only.

## macOS (not yet tested on a real Mac)

Needs an Intel or Apple Silicon Mac with macOS 14 or later and Apple's command line tools 16.2 or later (`xcode-select --install`). Then run `bash scripts/install-mac.sh`.

The script uses Bitcoin Core's own `depends` system instead of Homebrew, which no longer lists ready-made packages for Intel Macs. It downloads CMake, Ninja, GNU make, Qt, Boost, SQLite and libqrencode, checks fixed SHA-256 hashes, builds in `~/qilvano` and puts a `Qilvano Wallet` launcher on the Desktop.

## Virtual machine for older Intel Macs

`packaging/vm/build.sh <work-dir> <bin-dir>` turns the official Ubuntu 24.04 minimal image into a small VirtualBox disk with Qilvano Wallet, on Linux with KVM. `packaging/vm/installer.sh` creates the machine on the Mac with VirtualBox 7.1.18. The disk contains no wallet: each machine creates its own on first start.

The same script also makes `Qilvano-update.iso` (alone with `UPDATE_ONLY=1`). On a Mac that already has the machine, `packaging/vm/update-mac.sh` attaches it, then `sudo mount /dev/sr0 /mnt; sudo bash /mnt/update.sh` in the machine replaces the programs. The wallet is copied first and kept.

The machine logs in automatically and its user has `sudo` without a password; no remote login is installed. Only port 17333 is forwarded. Its kernel is held at the built version, so it does not get kernel security updates. Do not keep large amounts in it.
