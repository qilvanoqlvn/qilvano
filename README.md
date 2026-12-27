<p align="center"><img src="website/src/logo.svg" alt="" width="88" height="88"></p>
<h1 align="center">Qilvano (QLVN)</h1>
<p align="center">An independent, experimental cryptocurrency derived from Bitcoin Core v32.2.</p>
<p align="center">
<a href="docs/START.md">How to start</a> · <a href="docs/WHITEPAPER.md">White paper</a> · <a href="docs/BUILD.md">Build</a> · <a href="PROJECT_STATUS.md">Status</a> · <a href="docs/TEST_REPORT.md">Test results</a>
</p>

> **Experimental.** Nobody independent has audited the code, and a small network can be attacked. Do not put in it what you cannot afford to lose.

## What is Qilvano?

Qilvano lets people send coins to each other without a bank or a company in the middle. Every computer in the network checks every payment by the same rules. It keeps Bitcoin's transactions, scripts and signatures, and changes the supply, the block time and the difficulty rule.

| | Qilvano | Bitcoin |
|---|---|---|
| Maximum supply | 21 million | 21 million |
| Block time | 1 minute | 10 minutes |
| First block reward | 5 QLVN | 50 BTC |
| Halving | every 2,100,000 blocks, about 4 years | every 210,000 blocks, about 4 years |
| Difficulty changes | every block | every 2,016 blocks |
| Mining | SHA-256d | SHA-256d |

- **No premine and no reserved coins.** All coins come from mining. The [first block](docs/CONSENSUS.md#first-block) shows that nobody could mine before 27 December 2026.
- **No admin key.** Nobody can create coins outside the rules, freeze them or take them back.
- **No promised value.** There is no sale and no price. Anyone offering a profit on QLVN is running a scam.
- **Not quantum-resistant.** Like Bitcoin, it uses secp256k1 signatures.

![Qilvano Wallet](website/src/overview.webp)

## Documentation

| Topic | Read |
|---|---|
| **Use it** | [How to start](docs/START.md) · [Using a node, links and Tor](docs/NODE_SETUP.md) |
| **Understand it** | [White paper](docs/WHITEPAPER.md) ([PDF](docs/Qilvano-whitepaper.pdf)) · [Consensus rules](docs/CONSENSUS.md) · [Supply and rewards](docs/TOKENOMICS.md) · [Choice of mining algorithm](docs/MINING_ALGORITHMS.md) |
| **Build on it** | [Build](docs/BUILD.md) · [API](docs/API.md) |
| **Check it** | [Test results, failures included](docs/TEST_REPORT.md) · [Security and known risks](SECURITY.md) |
| **Follow it** | [Status](PROJECT_STATUS.md) · [Roadmap](docs/ROADMAP.md) · [Changes](CHANGELOG.md) |

## What is in this repository

| Folder | Content |
|---|---|
| `qilvano-core/` | node and wallet, derived from Bitcoin Core |
| `apps/` | simple miner and local block explorer (Python) |
| `scripts/` | build, everyday use and tests |
| `packaging/` | Windows version (WSL), virtual machine for older Intel Macs, unsigned Windows installer |
| `tools/` | genesis, supply and difficulty calculations |
| `tests/` | tests with several linked nodes |
| `website/` | the website |

## Help

The most useful help is to look for mistakes, above all in the difficulty rule, which is new code. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT, see [LICENSE](LICENSE). Most of the code was written by the Bitcoin Core developers, and their copyright notices are kept. Qilvano is not affiliated with them.
