# Consensus

Base: Bitcoin Core v32.1, commit `f0de87f040621468b956f01f526a43a010310501`. Everything not listed here is unchanged: UTXO model, scripts, SegWit, Taproot, ECDSA/Schnorr on secp256k1, SHA-256d proof of work, 4M block weight, 100-block coinbase maturity.

## Qilvano changes

| Rule | Value | Where |
|---|---|---|
| Subsidy | 5 QLVN, halved every 2,100,000 blocks (150 on regtest) | `GetBlockSubsidy`, `nInitialSubsidy` |
| Block time | 60 s | `nPowTargetSpacing` |
| Difficulty | damped, every block | `GetNextWorkRequiredDamped` |
| Easiest target | `0x1e0fffff` (about one million hashes) | `powLimit` |
| Block time ahead of the clock | 30 minutes at most (Bitcoin: 2 hours) | `MAX_FUTURE_BLOCK_TIME` |
| Soft forks | active from block 1 | `chainparams.cpp` |
| Genesis output | `OP_RETURN`, unspendable | `tools/genesis.py` |

## Difficulty rule

Next target = average target of the last 17 blocks × damped time ÷ expected time. Times are differences between median times past. Only a quarter of the deviation is applied, limited to −16 % / +32 %. The first 28 blocks keep the genesis target. This is the approach of DigiShield v3 and Zcash, not a new invention.

Median of 5 simulated runs (`tools/difficulty_sim.py`, raw data in `test-results/difficulty.json`):

| Rule | Blocks in the 24 h after 95 % of miners leave (ideal 1,440) | Same, after a 10-day outage |
|---|---:|---:|
| Bitcoin, 2016 blocks | 74 | 2,000+ (catch-up burst) |
| Bitcoin, 144 blocks | 329 | 1,550 |
| ASERT | 1,171 | 2,000+ (catch-up burst) |
| **Damped (chosen)** | **891** | **1,451** |

ASERT recovers faster after a departure, but it repays any delay with a burst of blocks. That is a poor fit for a network that may start late or stop for a while.

## Known limits

- Miners can lie about the time. With Bitcoin's two-hour limit and 30 % of blocks two hours ahead, the damped rule slowed to about 88 s per block in the simulation. Since 2026-12-27 the limit is 30 minutes: the same lie then gives about 58 s. A node whose own clock is more than 30 minutes late refuses good blocks until the clock is right. Programs built before this change still accept two hours.
- `PermittedDifficultyTransition` cannot bound one step, so low-work header spam protection is weaker than Bitcoin's during initial sync. `nMinimumChainWork` must be set once a network has history.
- 100 blocks of coinbase maturity is about 100 minutes here, versus about 16 hours on Bitcoin.
- Block download timeouts scale with block time: the base is 60 s here, versus 10 minutes on Bitcoin. Slow connections may be dropped while fetching large blocks. Review before a public testnet.
- Pruned nodes keep at least 288 blocks: about 5 hours here, versus 2 days on Bitcoin.
- SHA-256d hashpower can be rented cheaply. A small network is exposed to 51 % attacks.
