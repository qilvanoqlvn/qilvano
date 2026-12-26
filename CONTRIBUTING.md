# Contributing

You do not need to be a developer. Trying the wallet and reporting what is unclear helps too.

- **Report a problem:** open an issue with your system, what you did, what you expected and what happened. Remove addresses, IP addresses and file paths you want to keep private. **Never post a private key, a wallet file or a password.**
- **Security problem:** read [SECURITY.md](SECURITY.md) first.
- **Review:** the code that differs from Bitcoin Core matters most. It is listed in [docs/CONSENSUS.md](docs/CONSENSUS.md).
- **Change something:** keep each change small, add a test and say which tests you ran. A change to the consensus rules also needs a note in `docs/CONSENSUS.md` and its own commit.

Rules that do not change: no premine, no admin key, no backdoor, no new cryptography invented here, and no test turned off to get a good result.

A problem that also exists in Bitcoin Core belongs in the [Bitcoin Core project](https://github.com/bitcoin/bitcoin).
