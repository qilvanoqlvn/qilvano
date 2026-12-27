# Project status

Updated 2026-12-27. The main network is open, with a single entry point. Qilvano is experimental and nobody independent has audited it.

| Phase | State |
|---|---|
| 1 Analysis and preparation | Done |
| 2 Compile Bitcoin Core | Done (WSL2 Ubuntu 24.04) |
| 3 Qilvano fork | Done for the node and command line |
| 4 Consensus and genesis | Implemented and tested; the first block of the main network is final |
| 5 Regtest | Done |
| 6 Transactions and wallet | Done on the command line |
| 7 Mining | Basic CPU miner done; no pool support |
| 8 P2P and testnet | Two real computers linked on one home network (Windows PC and Intel Mac), with mining and a confirmed payment; the same two computers then linked through Tor only, not yet from two different Internet connections; an entry point for a public network for tests was opened on 2026-12-26, and nobody outside had joined when the main network replaced it |
| 9 Qilvano Wallet (graphical) | Works under WSL2, based on Bitcoin Core's Qt interface; ready-made machine for Intel Macs offered for download; Windows version through WSL, opened on one real Windows 11; the older unsigned Windows installer is blocked by Smart App Control |
| 10 Explorer and API | Basic local version done; no address history |
| 11 Website, design, white paper | Website in English, with a link to the source code; white paper draft 1 written |
| 12 Deep testing | Upstream unit suites: 153 of 153 pass; functional suites on a test build: 284 of 305 pass, 21 skipped for missing tools; memory checks: 374 of 374 pass; thread checks: no error found; fuzzing of 237 targets, 21 of them for longer: no Qilvano defect found, much longer runs still useful |
| 13 Independent audit | **Not done.** The owner chose to open the main network without waiting for it |
| 14–15 Main network | Open since December 2026, with one entry point that is not always on |

Evidence: `docs/TEST_REPORT.md`. Order of work: `docs/ROADMAP.md`.
