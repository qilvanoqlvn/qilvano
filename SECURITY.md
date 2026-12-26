# Security

Qilvano is experimental and **has not been audited**. Do not use it for anything of value.

| Risk | State |
|---|---|
| 51 % attack | Not solved: any small SHA-256d network can be overpowered with rented machines |
| Eclipse / Sybil | Bitcoin Core protections kept, but few peers and a single entry point make them much weaker |
| Unauthorized minting | Subsidy enforced by consensus; no admin key |
| Difficulty and timestamps | New code: simulated and tested, not independently reviewed |
| Header spam during sync | Weaker than Bitcoin, see `docs/CONSENSUS.md` |
| RPC theft of funds | Localhost only, cookie authentication; do not forward the port |
| Upstream fixes | Must be merged from Bitcoin Core; v32.2 was tagged but not released on 2026-12-25 |
| Quantum computers | **Not resistant**: secp256k1 signatures would be vulnerable |

Fuzzing, memory checks and thread checks found no defect in the Qilvano changes (`docs/TEST_REPORT.md`). That is not an audit.

To report a security problem privately, use **Report a vulnerability** in the **Security** tab of the GitHub page. Do not describe it in a public issue.
