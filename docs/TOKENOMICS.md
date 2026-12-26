# Token economics

Computed with exact integers by `python tools/emission.py`; results in `test-results/emission.json`.

| | Original proposal | Implemented |
|---|---:|---:|
| Initial reward | 50 QLVN | 5 QLVN |
| Halving | 210,000 blocks (146 days) | 2,100,000 blocks (4 years) |
| Issued after 1 year | 81.31 % | 12.52 % |
| Issued after 4 years | 99.90 % | 50.05 % |
| Last reward | 13.2 years | 115.8 years |
| Total | 20,999,949.9769 QLVN | 20,999,994.727 QLVN |

The second schedule was chosen. The first gives almost everything to the earliest miners.

The total is below 21 million because rewards are rounded down at each halving and the genesis reward cannot be spent. Dates assume exactly 60 seconds per block.

No premine, no founder share, no tax, and no key that can create coins. After emission ends, miners depend on fees alone; whether fees will be enough is unknown.
