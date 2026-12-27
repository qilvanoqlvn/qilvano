# Qilvano: peer-to-peer electronic cash with one-minute blocks

Qilvano developers. Version 1, December 2026.

**Abstract.** Qilvano (QLVN) is a separate electronic cash system built from Bitcoin Core. Payments go directly from one person to another, and a public chain of proof of work decides their order. It keeps Bitcoin's transactions, scripts, signatures and 21 million coin limit. It changes three things: a block is expected every minute instead of every ten, the difficulty is adjusted at every block, and each halving era has ten times more blocks with a reward ten times smaller. No coins are created in advance and no key can create or seize coins. This paper describes the rules, the reasons for them, what was tested and what is not solved. The main network started from zero in December 2026. The code has not had an independent audit.

## 1. Introduction

Bitcoin showed that strangers can agree on a shared list of payments without a bank [1]. Its rules are deliberately hard to change. Trying different ones therefore calls for a separate chain, with its own coins and its own history.

Qilvano is such a chain. It starts from Bitcoin Core v32.2 [2], whose code has been examined for years, and changes as little as possible. It does not claim new cryptography. Every change is listed here, with its cost.

A new chain does not inherit Bitcoin's security. Bitcoin is protected by the work of its miners, and a young network has very few of them. Section 7 explains what that means.

## 2. Transactions

A coin is an unspent output of an earlier transaction. To spend it, the owner signs a new transaction with a private key. Every node checks the signature, checks that the coin exists and has not been spent, and checks that no more is paid out than was put in. The difference is the fee, which goes to the miner.

These rules are Bitcoin's, unchanged: ECDSA and Schnorr signatures on the secp256k1 curve, scripts, SegWit and Taproot [3][4]. SegWit, Taproot and the other upgrades are active from block 1. One QLVN divides into 100,000,000 units.

Qilvano has its own network identifiers, ports, address prefixes and first block. A Qilvano node does not connect to Bitcoin nodes, and Bitcoin addresses are refused. An address starts with `qlvn1`. The first block holds the end of the hash of Bitcoin block 981864, found on 27 December 2026, so nobody could mine Qilvano before that day.

## 3. Proof of work

Miners group transactions into a block and search for a number that makes the double SHA-256 hash of the block header lower than a target. Finding it takes many attempts. Checking it takes one.

Each block contains the hash of the block before it. Changing an old payment means redoing the work of that block and of every block after it. Nodes follow the valid chain with the most work.

A new block is expected every 60 seconds. This is an average: some blocks come after a few seconds, others after several minutes.

## 4. What one-minute blocks change

The first confirmation comes sooner. The security of a payment, however, depends on the number of blocks and on the share of the computing power held by an attacker, not on the clock alone. The table uses the calculation from the Bitcoin paper [1]. It gives the number of confirmations needed so that an attacker succeeds less than once in 1,000 attempts.

| Attacker's share of the power | Confirmations needed | Expected time on Qilvano |
|---:|---:|---:|
| 10 % | 5 | 5 minutes |
| 20 % | 11 | 11 minutes |
| 30 % | 24 | 24 minutes |
| 40 % | 89 | 89 minutes |
| 50 % or more | no number is enough | — |

The table assumes that blocks reach every miner instantly. In reality two miners sometimes find a block at nearly the same time and one of the two is lost. This happens more often with short intervals, which wastes work and slightly helps large miners. The rate has not been measured on Qilvano.

Two other costs are certain. Blocks have Bitcoin's size limit but come ten times more often, so a full chain would grow up to ten times faster. Block headers alone take about 42 MB a year, instead of about 4 MB.

## 5. Difficulty

Bitcoin adjusts its target every 2,016 blocks. If most miners leave a small network, blocks can become very slow for a long time. Qilvano adjusts the target at every block instead:

```
average  = mean target of the last 17 blocks
expected = 17 × 60 seconds
actual   = median time of the last block − median time 17 blocks earlier
damped   = expected + (actual − expected) / 4
damped   = limited to between 84 % and 132 % of expected
target   = average × damped / expected, never above the easiest target
```

A median time is the median of the timestamps of 11 blocks, so a single false clock has little effect. Blocks 1 to 28 keep the first target. The method comes from DigiShield v3 and Zcash [5]; it is not new.

Four rules were simulated with 60-second blocks, five runs each. The table shows the number of blocks found in the 24 hours after a sudden event. The ideal is 1,440.

| Rule | After 95 % of miners leave | After a 10-day stop |
|---|---:|---:|
| Bitcoin, every 2,016 blocks | 74 | 2,000 or more |
| Bitcoin's method, every 144 blocks | 329 | 1,550 |
| ASERT [6] | 1,171 | 2,000 or more |
| Qilvano | 891 | 1,451 |

ASERT recovers better when miners leave. After a stop, though, it issues a burst of blocks to catch up. Qilvano was designed for a network that may start slowly or stop for a while, so the damped rule was chosen.

The rule has a known weakness: miners can lie about the time. With Bitcoin's limit of two hours, and 30 % of blocks stamped that far ahead, the simulation slows to about 88 seconds per block. Qilvano therefore accepts block times at most 30 minutes ahead; the same lie then gives about 58 seconds.

## 6. Issue of coins

The first transaction of each block pays the miner new coins and the fees of the block. The reward starts at 5 QLVN and is halved every 2,100,000 blocks, about four years.

| Time after the start | Share of the 21 million issued |
|---|---:|
| 1 year | 12.52 % |
| 2 years | 25.05 % |
| 4 years | 50.05 % |
| 10 years | 81.31 % |
| 20 years | 96.89 % |

The exact total is 20,999,994.727 QLVN, because rewards are rounded down at each halving. The last reward comes after about 116 years. Dates assume exactly 60 seconds per block.

The output of the first block cannot be spent, so the first coins go to whoever mines block 1. There is no premine, no share for the developers and no tax on blocks. Every node calculates the allowed reward itself and refuses a block that pays one unit too much.

![Share of the 21 million coins issued over time](whitepaper-supply.svg)

This schedule still favours early miners: half of all coins are issued in the first four years. After the last reward, miners will live on fees alone. Whether fees will be enough is unknown, for Qilvano as for Bitcoin.

## 7. Security and known limits

**Majority attack.** Whoever holds more than half of the computing power can reverse their own recent payments and block those of others. They cannot take other people's coins or create extra ones. SHA-256 computing power can be rented, and a small network can be overpowered at low cost. This problem is not solved.

**Mining hardware.** SHA-256 machines built for the purpose are far faster than home computers, so home mining would not last on a successful network. RandomX, designed for ordinary processors, was considered. Qilvano keeps SHA-256d, as in Bitcoin, because it needs no new code; other algorithms verify more slowly or need a larger code base.

**First synchronisation.** Bitcoin nodes know a minimum amount of work and use it to reject false chains early. A new network has no history, so this protection is weaker.

**Few nodes.** With few participants it is easier to surround a node with false neighbours. A node also shows its Internet address to the nodes it talks to.

**Quantum computers.** Qilvano is not resistant to them. A sufficiently powerful quantum computer could work out private keys from public keys, as with Bitcoin.

**Privacy.** All payments are public. Addresses are not names, but they can often be linked together.

**Lost keys.** Nobody can recover a lost key, cancel a payment or freeze coins.

## 8. State of the work

The node, the graphical wallet, a simple miner and a local explorer exist and work. Results as of 27 December 2026:

- Bitcoin Core's 154 unit test suites, adapted to Qilvano, all pass.
- Of its 305 functional tests, 283 pass and 22 were skipped because they need tools or programs that were not available. They ran on a separate test build.
- Memory checks pass, and a first round of random-input testing found no fault in Qilvano's changes.
- The 16 network tests specific to Qilvano pass. They cover double spends, excess rewards, halving and the choice of the chain with the most work.
- Two computers on one home network exchanged blocks and a confirmed payment.

Not yet done: use by many people, a test between homes over the Internet, long runs, and an independent audit. The main network was opened before that audit, by the choice of the developers, so its users should risk only what they can lose. Failures are recorded with the successes in `TEST_REPORT.md`.

## 9. Conclusion

Qilvano keeps the parts of Bitcoin that have been tested longest and changes the pace of blocks, the adjustment of difficulty and the issue of coins. Each choice has a cost, given above. The next steps are public review of the code and more computers in the network, with several entry points.

There is no sale and no price. Nothing in this paper is an offer or a promise of value.

## References

1. S. Nakamoto, *Bitcoin: A Peer-to-Peer Electronic Cash System*, 2008.
2. The Bitcoin Core developers, *Bitcoin Core*, version 32.2.
3. E. Lombrozo, J. Lau, P. Wuille, *BIP 141: Segregated Witness*, 2015.
4. P. Wuille, J. Nick, T. Ruffing, A. Towns, *BIPs 340, 341 and 342: Schnorr signatures and Taproot*, 2020.
5. D. Hopwood and others, *Zcash Protocol Specification*, section on difficulty adjustment.
6. M. Lundeberg, J. Toomim and others, *ASERT difficulty adjustment (aserti3-2d)*, 2020.
