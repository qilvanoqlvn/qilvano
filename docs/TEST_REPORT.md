# Test report

Host: a 2-core x86-64 laptop with 8 GB RAM, Windows 11 and WSL2 Ubuntu 24.04. Date: 2026-12-25.

| Check | Result |
|---|---|
| Bitcoin Core v32.1 archive hash and signatures | PASS: 8 valid signatures, 3 from upstream trusted keys, 1 key now expired |
| Build of unmodified Bitcoin Core (`bitcoind`, `bitcoin-cli`) | PASS; mined 101 regtest blocks |
| Build of Qilvano Core (`qilvanod`, `qilvano-cli`) | PASS |
| Python tool tests | PASS: 7 of 7 |
| `tests/integration.py` on real nodes | PASS: 14 of 14 |
| Manual testnet run, first genesis | PASS: 12 proof-of-work blocks, 60 test coins, explorer opened from Windows |
| Manual testnet run, current genesis | PASS: 2 proof-of-work blocks, explorer answered inside Ubuntu |
| Build of Qilvano Wallet (`qilvano-qt`) | PASS |
| Interface unit tests (`test_bitcoin-qt`) | PASS: 6 of 6 classes, after replacing Bitcoin's genesis hash and URI prefix |
| Wallet operated through its window on a private regtest | PASS: send 12.5 QLVN and confirm, receive with QR code, encrypt, back up, restore, clean exit |
| Launcher with the existing testnet wallet | PASS |
| Second empty node linked to the running wallet with `connect`, same computer | PASS: 127 blocks synced, same tip, `verifychain` true |
| Build with Clang 18 on Linux, wallet included | PASS: no errors or warnings; the three programs report their version |
| Mac installer | PARTIAL: script check, download hashes, base libraries and configuration checked on Linux. NOT RUN on a Mac |
| Virtual machine for old Intel Macs, booted with QEMU/KVM on this PC | PASS: starts twice, creates its wallet, synced 127 blocks from the PC wallet, mined 43 blocks received by a linked node, kept them after a hard power cut, shutdown button. The first builds failed: no SATA driver at boot, chain lost at shutdown; both fixed and retested |
| Its installer with VirtualBox 7.1.18 tools on Linux | PARTIAL: disk check, copy, machine and port settings PASS. First run on a real older Intel Mac: FAIL, a command left by a removed VirtualBox was taken for an installed one. Fixed and reproduced with stand-in commands. After installing VirtualBox, the machine started on the Mac and opened the wallet |
| First link between two real computers on one home network: Windows PC to Intel Mac | PASS: connected from the PC; the PC sent the Mac 34,163 bytes of blocks, 127 blocks of 269 bytes. |
| First payment between two real computers, made by hand in the wallet windows | PASS: 9.9999823 test QLVN from the PC to the Mac, fee 0.0000177, confirmed in block 134 mined on the Mac, whose reward of 5.0000177 includes the fee. Checked from the PC node |
| Building with Windows tools on Windows | FAIL: tool blocked by Smart App Control |
| Windows program cross-compiled on Ubuntu, with installer | PASS |
| `tests/integration.py` on the Windows node under Wine 9.0 | PASS: 14 of 14. In a later partial rerun under load, the mainnet refusal test exceeded its 30 s limit once. The refusal itself then worked in every one of 30 checks; cause of the delay not found |
| Windows installer and wallet under Wine | PASS: install, create a wallet, mine 3 blocks accepted by a Linux node, translated interface, uninstall keeps the wallet, reinstall reopens it. Icons were black on dark blue: fixed |
| Wallet language, 2026-12-25 | PASS on Linux with a non-English system language: the window opens in English by default, and in French when `lang` is set to `fr`. `test_bitcoin-qt` 6/6. |
| Windows installer rebuilt in English | PASS under Wine with a non-English system language: installer and first window in English. `tests/integration.py` on it: 12 of 14 in the first run; the 2 others exceeded their 30 s limit while Wine itself was starting, and passed when run again. The delay could not be reproduced; cause not found. NOT RUN on real Windows |
| Mac virtual machine rebuilt in English | PASS under QEMU: starts, opens the wallet and creates it, all in English, shutdown button. NOT RUN in VirtualBox |
| Update of an existing Mac virtual machine | PASS under QEMU on the first disk: before, 71 blocks and 355 test QLVN in a wallet not yet in English; after, the same blocks and coins in English, with a copy of the wallet. Then run on the real Mac: the machine came back, linked to the PC again and reached the same block, 485. The language and balance on the Mac were not seen from the PC |
| New data folder opened first with the launcher | FAIL, then fixed: the wallet was stored beside the `wallets` folder and not reopened. Fixed and retested: a new folder gets `wallets/main`; a wallet from the earlier version is still found and reopened |
| All translations renamed to Qilvano, wallet opened in English, German, French, Spanish and Japanese | PASS: QLVN everywhere. German and Spanish are partly in English because Bitcoin Core's own translations are incomplete. The test computer has no Japanese font. The Windows installer was not rebuilt with these translations |
| Build from a fresh clone holding one commit | PASS: unit suites 153 of 153 with the data file, `tests/integration.py` 14 of 14, wallet interface 6 of 6, tool tests 10 of 10. The functional suites were not repeated |
| Mac virtual machine with neutral settings, built from that clone | PASS under QEMU: US keyboard, UTC, wallet `main`; the update disc copied the wallet and restarted with it. NOT RUN in VirtualBox |
| Opening the Windows wallet repeatedly under Wine | 19 of 20: it closed once right after opening, during a parallel test run. Not reproduced, cause unknown |
| Windows programs on real Windows 11, Smart App Control on, unsigned (2026-12-27) | BLOCKED by Windows: `qilvanod.exe` and `qilvano-qt.exe` do not start. `qilvano-cli.exe -version` ran. The protection was left on. NOT RUN on a computer without Smart App Control |
| Windows version through WSL on the same real Windows 11, Smart App Control on (2026-12-27) | PASS after four failed builds: the file, marked as downloaded from the Internet, installs without being blocked; opened from the Start menu, the wallet makes `main` and had 598 blocks through Tor within 30 s without typing anything; clean closing and second start. For the test, other ports were set because the owner's wallet was running. The final file was installed and opened the same way. NOT RUN: a double-click with the mouse, mining, a computer without WSL, Windows 10. SHA-256 of `Qilvano-Windows.wsl`: `7951b13370963e2047c6af045eb300c0ff35fbd969205b58750bb788a45f7eb9` |
| `Qilvano-Windows.wsl` downloaded from the public page without an account (2026-12-27) | PASS: same SHA-256 |
| Automated code review with Codex (2026-12-27); not an independent audit | 5 points. Corrected: limit on block times, rounding in the difficulty simulation (published figures unchanged), hidden wallet errors in `scripts/qilvano.sh`. Partly wrong: rewards are already tested on the normal build. Left until a main network has history: minimum chain work |
| Limit of 30 minutes on block times: unit suites and `tests/integration.py` on the normal build | PASS: 375 of 375, and 15 of 15 with a new test of the limit |
| Same change: complete upstream functional series on the test build | First run: 280 passed, 3 failed, 22 skipped of 305. The 3 (`feature_taproot`, `feature_bip68_sequence`, `mempool_limit`) moved a clock further than the new limit; their clocks were adapted, no check was removed, and they pass. `wallet_anchor` had been adapted before that run. The complete series was not repeated afterwards |
| `tests/wallet_open.sh` (new) | PASS: 8 of 8. A missing wallet is made; a damaged one shows its error and its file is untouched |

## Main network, 2026-12-27

Sources: Bitcoin Core v32.2 fixes merged (tag commit `361336e`; its downloads were not on bitcoincore.org yet), final first block, main network allowed to start.

| Check | Result |
|---|---|
| First block computed again by `tools/genesis.py verify`; Bitcoin block 981864 read from two public explorers | PASS |
| `tests/integration.py`, normal build | PASS: 16 of 16. New: a private chain on the rules of the main network with real proof of work, difficulty compared with the Python model, 5 QLVN per block and nothing else, first reward unspendable; the three networks and Bitcoin messages stay apart |
| Unit suites, normal build | 374 of 375, then PASS. `miner_tests` held 110 blocks computed on the draft first block; they were computed again. One more test file had to follow a class changed by v32.2 |
| Interface tests (`test_bitcoin-qt`) | PASS: 6 of 6 classes |
| Upstream functional tests, test build | PASS: no failure. 283 of 305 passed, 22 skipped for missing tools |
| `tests/wallet_open.sh`, `tests/tor_link.sh`, `tests/entry_node.sh` through the real Tor network | PASS |
| Entry point of the main network | PASS: starts on the final first block with its own Tor address, beside the old one |
| Windows version of the main network, on the real Windows 11 with Smart App Control on, file marked as downloaded | PASS: installs without being blocked, opened twice, new wallet with a `qlvn1` address, linked to the entry point through Tor, clean exit. The first build is not the published one: a command of `docs/START.md` did not find the programs, which was corrected and tried again. Not run: mining on the real chain before its publication, a computer without WSL |
| Mac machine of the main network | PASS under QEMU: opens by itself, linked to the entry point through Tor within two minutes. This build was not run on a real Mac; an earlier one was |
| Long runs, use by other people, independent audit | NOT DONE |
| Public Mac package on a real Intel Mac (2016, macOS 12.7.6), VirtualBox (2026-12-27) | PASS: file checked, machine created and started by `installer.sh`, wallet `main` open in English about a minute later. Two changes for the test only: another machine name and port, because an earlier Qilvano machine was already there. Linking, mining and payments NOT RUN in this machine |
| Mac machine that joins the public test network by itself (2026-12-27) | PASS under QEMU after two failures: about one minute after its first start, 598 blocks through Tor without typing anything. The failures: the build left a data folder in the machine, so it did not see that it was new. `tests/entry_node.sh` with the new `join` check: 7 of 7. This build has NOT RUN on a real Mac; the previous one did. SHA-256 of `Qilvano.vmdk`: `2477ac48670cc4d75d53226aaf1980c4be075df1e8b9b5bb130135fab6635464`, of `Qilvano-Mac.zip`: `7d79882d593e4ee87e75e3482d8e19b31e05ccc367dba0bded0eba44120d284f` |
| `Qilvano-Mac.zip` downloaded from the public page without an account (2026-12-27) | PASS: same SHA-256. Not installed on a real Mac from this download |
| Upstream unit suites on Qilvano | PASS: 153 of 153, none disabled. `script_assets_tests` does nothing without a data file from the `bitcoin-core/qa-assets` repository; earlier versions of this report wrongly counted it as passed. Run separately with that file (2,244 entries, `DIR_UNIT_TEST_DATA`): PASS |
| The same suites with the clock 60 days ahead | PASS: 152 of 153, `script_assets_tests` not run |
| The 40 suites that first failed, rerun with Bitcoin's `chainparams.cpp` and all other Qilvano code | 38 of 40 pass; the other 2 differ only by the QLVN unit and the signed-message prefix |
| Upstream functional suites, first run on the normal build | 194 passed, 90 failed, 21 skipped of 305 |
| Upstream functional suites after porting, complete run on the test build (see below) | 282 passed, 1 failed, 22 skipped of 305, none disabled |
| The failed one, `p2p_tx_download`, repeated | 21 of 22. The one failure came from the way it was repeated (two copies building the same start chain). See below for the first failure |
| `interface_gui`, skipped above because the test build has no window, run on the normal build | PASS |
| Unit suites under AddressSanitizer and UndefinedBehaviorSanitizer, clang 18 | PASS: 374 of 374 programs, libraries included; `script_assets_tests` run separately with its data file. No memory error, leak or undefined behaviour |
| Fuzzing with the same checks, all 237 targets, 30 s each | 235 passed, 2 failed: `connect_block` and `wallet_create_transaction`. Both failures were in the test code (it spent a 50-coin reward, and used a Bitcoin-format key). Fixed, both pass |
| Longer fuzzing, 21 sensitive targets, 7 min each | PASS: 21 of 21, 10,575,655 runs |
| The same 21 targets again, 20 min each | PASS: 21 of 21, 33,442,509 runs, no crash |
| After the change of the About text and problem reports (2026-12-26) | PASS: unit suites 375 of 375, `tests/integration.py` 14 of 14, 6 window suites. The new error windows were not opened |
| After adding the regtest snapshot entry at height 200 | PASS: unit suites 153 of 153 with the data file, `tests/integration.py` 14 of 14, wallet interface 6 of 6, `feature_assumeutxo`, `wallet_assumeutxo` and `rpc_dumptxoutset` on the test build |
| After the launcher fix, normal build: `tests/integration.py`, wallet interface suite, tool tests | PASS: 14 of 14, 6 of 6, 10 of 10 |
| Windows installer rebuilt from the copy without history | PASS under Wine: silent install, first window in English, `tests/integration.py` 14 of 14 (run one class at a time). Not tried on real Windows |
| Mac virtual machine rebuilt from the copy without history | PASS under QEMU: starts, wallet `main` created, UTC. Not run in VirtualBox |
| Both rebuilt on 2026-12-26 with the new About text | PASS: Windows under Wine, silent install and `tests/integration.py` 14 of 14, window not looked at this time; Mac machine under QEMU, wallet opens and `main` is created. Not tried on real Windows, not run in VirtualBox. SHA-256: `Qilvano-Wallet-Setup.exe` `85e99aec8271e1bc42e83dc07581a50ce0aac22bc2efcc76cc16890ad2aac27e`, `Qilvano.vmdk` `7d2fe855143b79677c2be44bcfdd1f0215d61fcc70a57b7dcb975647550ce1a4` |
| Entry point for a public test network, `tests/entry_node.sh`, regtest through real Tor (2026-12-26) | PASS after two failures: runs beside the wallet, holds no wallet, no direct connection, chain to a newcomer, payment and block both ways, restart keeps the address. First failures: a new Tor needed about a minute to start; and an entry point without blocks asked an empty newcomer for the chain and waited until the next block. The second is Bitcoin Core behaviour, reproduced without Tor; the entry point must have the chain first |
| The same on the real test chain, not announced | PASS: a new node that knew only the entry point received 598 blocks through Tor in 19 s. Linking the entry point to the wallet was slow, about 5 minutes: 2 of 4 new Tor paths to the wallet did not answer in 50 s, against 4 of 4 to the entry point in under 2 s. Cause not proven; the wallet was then retrying a computer that was switched off. All on one computer and one Internet line |
| `tests/tor_link.sh` after this change | PASS: 6 of 6 checks |
| Joining the open test network with only the public page (2026-12-26) | PASS: address read from `docs/START.md`, new Tor, 598 blocks after 25 s. Programs already built from the same source; same computer and Internet line as the entry point |
| Entry point started by Windows at logon, stopped by force (2026-12-27) | PASS for the restart: back alone after 31 s with the same address. Joining as a newcomer: FAILED once in the 3 minutes after the forced stop (no link in 2 minutes), then passed twice, linked and complete 17 s and 108 s after Tor was ready. Likely cause, not proven: Tor still pointed to the stopped program. NOT RUN: a real restart of the computer |
| Search for personal traces in both packages | PASS: none in the disk image, the update archive or the installed Windows programs. Matches came from Ubuntu, time zone and locale lists; one neutral build path remains in `qilvano-qt.exe` |
| Website, night-blue design with the Outfit font, in Chromium at 360, 768, 900 and 1280 pixels | PASS: no sideways scroll, no console error, links resolve, first block hash recalculated and equal to the built-in value. Not tried in Safari or Firefox |
| Two regtest nodes linked through the real Tor network, each with its own Tor, direct Internet access blocked for both | PASS: 3 QLVN one way and 1 QLVN back, confirmed, same chain. Payment seen after 7 s. Only sockets to 127.0.0.1, and the real addresses are absent from the logs and saved peers |
| The same, linking time | 3 s, 77 s and about 90 s. A first attempt often fails because a new Tor address is not known yet; the node tries again after a minute. Two test scripts that waited 40 s and 55 s failed for this reason |
| Tor mode of `scripts/qilvano.sh`: `tests/tor_link.sh` | PASS: link and 101 blocks, no direct socket, second start refused, quick restart keeps the address, Tor ends with the node, no start without Tor. Its first runs failed on two mistakes in the test itself |
| `scripts/qilvano.sh` with Tor mode off | PASS: starts and works as before, no Tor process |
| Update disc with Tor on a Mac virtual machine | PASS under QEMU: Tor installed from the disc, wallet kept, linked by itself to a node in Tor mode, blocks received, only the Tor process speaks to the Internet |
| Existing test network wallet reopened in Tor mode, then linked to a Mac virtual machine updated from a disc holding its Tor address | PASS under QEMU: same balance and height, 500 blocks received through Tor in under two minutes |
| Unit suites under ThreadSanitizer, clang 18 | PASS: 373 of 374 programs, no data race or deadlock found. `script_assets_tests` skipped, its data file was not given |
| `tests/integration.py` on the program built with ThreadSanitizer | PASS: 14 of 14, no data race or deadlock found. First run 13 of 14: this slow build mined 21 blocks in the 45 s allowed and the test needs more than 30. It passed with more time (`MINING_SECONDS=400`), its checks unchanged |
| Two real computers linked through Tor: Windows PC and Intel Mac (VirtualBox), same home network | PASS: the first-version Mac machine updated from the disc, link made by itself in under a minute, PC caught up from block 500 to 548, same chain. The PC wallet has sockets to 127.0.0.1 only and the Mac no longer answers on its direct port. Nine earlier tries did nothing: the update line was typed while the terminal inside the machine was closed. No payment sent over this link yet, and not tried from two different Internet connections |
| Tor in a newly built virtual machine (`provision.sh`), Tor mode on macOS itself | NOT RUN |

## What the integration tests cover

- Three connected regtest nodes: sync, payments, fees, confirmations.
- Refusal of double spends, inflated outputs and a block paying one unit too much.
- Halving and exact supply against the independent Python model.
- Encrypted wallet backup and restore; restart after a forced kill; network without its first node; reorganisation to the chain with most work.
- Mainnet, testnet4 and signet refuse to start; regtest, testnet and Bitcoin-magic peers do not connect.
- Testnet proof of work, and C++ difficulty equal to the Python model at every block.
- Miner and explorer against a live node.

## How the upstream unit suites were ported

First run: 113 of 153, then 129, now 153 (each count includes the skipped suite). No failure pointed to a bug in the node. What changed in the tests:

- **Addresses and keys:** re-encoded with Qilvano prefixes by `tools/convert_test_vectors.py`. The hashes and keys inside are unchanged.
- **Peer encryption and signed messages:** recomputed by `tools/gen_unit_vectors.py` with Bitcoin Core's Python test cryptography. It reproduces all upstream vectors before computing Qilvano's.
- **Amounts, port and halving height:** 5-coin reward, port 17333, block 2,100,000.
- **Difficulty:** the four Bitcoin retarget tests keep Bitcoin's parameters. A new test compares Qilvano's rule with the Python model.
- **Miner:** 110 new test blocks. SegWit and BIP68 are active from block 1, so the test now expects a template with time-locked transactions to be refused.
- **UTXO snapshot:** the regtest entry at height 110 was computed by this node, so it detects later changes but is not an independent check.
- **Initial sync:** two tests relied on Bitcoin's minimum chain work or on an old genesis block. They now set the state they need.

## How the upstream functional suites were ported

Command: `scripts/functional-tests.sh --extended`. No failure pointed to a consensus, wallet or network bug. One real defect was found: the inherited launcher program still started `bitcoind`, `bitcoin-qt` and `bitcoin-cli`. It is now named `qilvano` and starts Qilvano's programs, and `-version` names the right program.

**The program tested is a separate test build**, made from the same source plus `tests/functional/test-build.patch`. It is never distributed. The patch:

- sets the regtest reward to 50 coins, because hundreds of upstream amounts assume it;
- lets mainnet, testnet4 and signet start, because some tests need them;
- adds the UTXO snapshot entry at height 299 used by the upstream snapshot tests.

The real 5-coin emission and the refusal to start mainnet are tested on the normal build by `tests/integration.py`. The complete functional series was not repeated on the normal build after porting.

What changed in the tests:

- **Names, addresses, keys, ports and network magic:** Qilvano's values. Deliberately wrong addresses were rebuilt with the same errors.
- **Clock:** test chains start at the genesis time, which is the present day. `tools/clock_shift.c` moves the calendar clock 60 days ahead. The fee test compares file dates, so it runs with the real clock.
- **Block spacing:** limits written for 10-minute blocks use 60 seconds (`feature_assumevalid`, `p2p_handshake`, `p2p_initial_headers_sync`).
- **Difficulty:** `mining_mainnet` checks 90 blocks against the Python model, and that a block with too easy a target is refused. It replaces Bitcoin's 2016-block retarget data.
- **Genesis:** its output cannot be spent and its block is smaller, so some filter and pruning tests use block 1 or a height one block later.
- **Block statistics:** new data, and the generator was repaired. Sizes, weights and SegWit counts equal Bitcoin's; the fees of the last block differ.

Independent checks: the UTXO set hashes at heights 100, 298 and 299 equal the values published in Bitcoin Core's own tests. Other expected block hashes were computed by this node, so they only detect later changes.

The failure of `p2p_tx_download` in the complete run: a test limited to 2 seconds saw nothing happen for 3.7 seconds. Its own 2-second limit was noticed 1.7 seconds late, so the most likely cause is a pause of the whole computer. Qilvano does not change the code this test covers.

Skipped, with the same reasons as upstream: 7 tests need old Bitcoin Core releases, 5 need USDT tracing, 3 need IPC, 2 need special network addresses, 3 need programs that are not built (one of them passes on the normal build), 1 needs `plyvel` and 1 needs ZMQ.

## How the fuzz targets were adapted

Command: `scripts/security-tests.sh`. No failure pointed to a bug in the node.

- **Reward and genesis time:** targets that build blocks use 5 coins and Qilvano's genesis time.
- **Header pre-synchronisation:** the target sets a high minimum chain work, as Bitcoin has. Qilvano has no such minimum yet (see "Known limits" in `CONSENSUS.md`).
- **Difficulty:** a new target, `pow_damped`, checks Qilvano's difficulty rule with random block times and targets.
- **UTXO snapshot:** regtest has one more entry, at height 200, for the target `utxo_snapshot`. With a 50-coin reward the same calculation gives the value published by Bitcoin Core.

Limits: the fuzz program accepts fake proof of work, so it does not test that check. It started without Bitcoin Core's collection of saved inputs and ran for minutes, not weeks, so it explored less code than upstream does. The thread checks used the standard C++ library of Ubuntu, not one rebuilt for these checks as Bitcoin Core does, and the wallet window was not included.

## Not covered

Except for the link above, all nodes ran on one computer. Not tested: a link between two homes over the Internet, NAT, IPv6, long runs, performance, fuzzing for weeks, thread checks of the wallet window, the programs on real Windows and macOS. A test pass is not a security audit.
