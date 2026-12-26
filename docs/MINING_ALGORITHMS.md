# Mining algorithm comparison

Qualitative comparison; no benchmark was run for this table.

| | SHA-256d | RandomX | Scrypt | KawPoW |
|---|---|---|---|---|
| Best hardware | ASIC | CPU | ASIC | GPU |
| Home computers | Not competitive once ASICs arrive | Yes | Not competitive | With a GPU |
| Rentable hashpower for 51 % attacks | Very high | Moderate (botnets too) | High | High |
| Integration work | None | High: large library, slow verification | Moderate | High |

Qilvano keeps SHA-256d for the experimental phase. It does **not** meet the goal of mining on home computers in the long run: RandomX is the candidate to study before any mainnet. Such a change would need open discussion and new tests.
