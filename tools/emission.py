#!/usr/bin/env python3
"""Exact integer emission model, mirroring GetBlockSubsidy() in Qilvano Core."""
import json, sys

COIN = 100_000_000
CAP = 21_000_000 * COIN
SPACING = 60
YEAR_BLOCKS = 365.25 * 86400 / SPACING


def subsidy(height, initial, interval):
    h = height // interval
    return 0 if h >= 64 else initial >> h


def supply_through(height, initial, interval):
    """Units issued by blocks 1..height (the genesis output is unspendable)."""
    total, h = 0, 0
    while h < 64 and initial >> h and h * interval <= height:
        lo, hi = max(1, h * interval), min(height, (h + 1) * interval - 1)
        total += max(0, hi - lo + 1) * (initial >> h)
        h += 1
    return total


def report(name, initial, interval):
    eras = 0
    while initial >> eras:
        eras += 1
    last = eras * interval - 1
    total = supply_through(last, initial, interval)
    assert total <= CAP, f"{name} exceeds the cap"
    assert subsidy(last, initial, interval) > 0 and subsidy(last + 1, initial, interval) == 0
    y = lambda n: round(100 * supply_through(int(n * YEAR_BLOCKS), initial, interval) / CAP, 2)
    return {"scenario": name, "initial_qilvano": initial / COIN, "halving_blocks": interval,
            "halving_years": round(interval / YEAR_BLOCKS, 3), "total_units": total,
            "total_qilvano": f"{total // COIN}.{total % COIN:08d}", "last_reward_height": last,
            "end_years": round(last / YEAR_BLOCKS, 2),
            "percent_issued_by_year": {str(n): y(n) for n in (1, 2, 4, 10, 20)}}


if __name__ == "__main__":
    out = [report("A-prompt", 50 * COIN, 210_000), report("B-implemented", 5 * COIN, 2_100_000)]
    json.dump(out, sys.stdout, indent=1)
    print()
