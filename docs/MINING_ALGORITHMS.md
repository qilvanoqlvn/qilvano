# Mining algorithm comparison

Qualitative comparison; no benchmark was run for this table.

| | SHA-256d | RandomX | Scrypt | KawPoW |
|---|---|---|---|---|
| Best hardware | ASIC | CPU | ASIC | GPU |
| Home computers | Not competitive once ASICs arrive | Yes | Not competitive | With a GPU |
| Rentable hashpower for 51 % attacks | Very high | Moderate (botnets too) | High | High |
| Integration work | None | High: large library, slow verification | Moderate | High |

**Chosen on 2026-12-27: SHA-256d, as in Bitcoin, also for the main network.** It adds no new code and has been used by Bitcoin since 2009. Two costs are accepted: home computers will not stay competitive if specialised machines join, and a small network can be overpowered with rented machines. This second risk is not solved.
