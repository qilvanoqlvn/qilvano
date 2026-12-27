# Changelog

## Unreleased

- Restarted from an unmodified Bitcoin Core v32.1 import.
- Qilvano network identity, emission, per-block difficulty and genesis blocks.
- Mainnet, testnet4 and signet refuse to start.
- Miner, explorer, tools, tests and documentation.
- First successful build and integration tests under WSL2; launcher script `scripts/qilvano.sh`.
- `qilvanod -version` and `-help` work without choosing a network.
- Final name Qilvano (QLVN), with its own network magic, address prefixes, genesis blocks, program names and data folder.
- macOS build script `scripts/install-mac.sh` (untested on a Mac), `connect` and `peers` commands. The launcher no longer asks the router to open a port (`-natpmp=0`).
- Ready-made VirtualBox machine for Intel Macs too old for a native build (`packaging/vm`).
- Windows installer for Qilvano Wallet, cross-compiled and unsigned (`packaging/windows`). Icons are recolored on Windows too.
- All 153 upstream unit suites ported to Qilvano, with converters for the test vectors. Regtest accepts a UTXO snapshot at height 110, used by those tests only.
- Upstream functional suites ported, with `scripts/functional-tests.sh` to run them on a separate test build.
- Fixed the launcher program: it is named `qilvano` and starts Qilvano's programs instead of Bitcoin's. `-version` shows the right program name.
- Wallet opens in English by default, whatever the language of the computer; the other languages stay available in Settings > Options > Display. Windows installer and Mac virtual machine in English.
- Update disc for existing Mac virtual machines (`packaging/vm/update.sh`, `update-mac.sh`): replaces the programs, copies the wallet first and keeps it.
- Website draft in English (`website/index.html`, made from `website/src` with `build.py`): one page on night blue in the Outfit font (SIL Open Font License), with metal coins drawn in Blender (`website/src/coin.py`), the rules, a comparison with Bitcoin, a real wallet picture, the project status and questions. Shortened on 26 December 2026. Nothing is loaded from other sites. Not published.
- `scripts/security-tests.sh`: unit suites with memory checks, and fuzzing. Fuzz targets adapted to Qilvano, with a new one for its difficulty rule. Regtest accepts a UTXO snapshot at height 200, used by fuzzing only.
- Launcher: new wallets are named `main` and stored in the `wallets` folder, also on a new data folder; existing `principal` wallets keep working. The Mac update stops if it finds no wallet folder to copy.
- All translations name Qilvano and QLVN instead of Bitcoin. Texts where the name could not be replaced safely are shown in English. The standard name "Partially Signed Bitcoin Transaction" stays.
- Texts for the Mac scripts and the node guide in English. The virtual machine has a US Mac keyboard and UTC by default (`VM_LAYOUT`, `VM_VARIANT`, `VM_ZONE`).
- White paper, draft 1 (`docs/WHITEPAPER.md` and PDF). `tools/build_whitepaper.py` checks its figures against the emission tool and the saved simulations, and draws its chart.
- Windows and Mac packages are built with UTC file dates.
- The About window no longer sends users to Bitcoin Core's website and source code for this program, and error messages no longer ask them to report problems on Bitcoin Core's page.
- Website, `SECURITY.md` and `docs/START.md` prepared for the public source code.
- Block times are accepted up to 30 minutes ahead instead of 2 hours. The Mac and Windows downloads (`test-1`, `test-2`) were built before this change and still accept 2 hours; they follow the same chain.
- `scripts/qilvano.sh` no longer hides the error of a wallet that does not open, and makes a new one only when there is none.
- Mining algorithm decided: SHA-256d, as in Bitcoin.
- Windows version as a WSL system (`Qilvano-Windows.wsl`), which joins the test network by itself.
- First download: the ready-made machine for Intel Macs (`Qilvano-Mac.zip`).
- `scripts/qilvano.sh join` enters the public test network. A new Mac machine does it by itself.
- Public test network open, with one entry point (`docs/START.md`).
- `scripts/qilvano.sh entry`: a public entry point beside the wallet, always through Tor and without coins. Test: `tests/entry_node.sh`.
- `docs/START.md`: how to start. `scripts/security-tests.sh tsan`: thread checks.
- Tor mode in `scripts/qilvano.sh` (`tor on`, `tor off`): links through Tor only and hides the IP address. It refuses to start without Tor. Test: `tests/tor_link.sh`. The Mac virtual machine and its update disc include Tor.
- First payment between two real computers on the test network.
- Qilvano Wallet: graphical wallet based on Bitcoin Core's Qt interface, with an original logo and theme. Payment links use `qilvano:`.
