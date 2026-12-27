#!/usr/bin/env python3
"""Compare difficulty rules for 60-second blocks under hashrate shocks.

bitcoin2016: Bitcoin's rule. bitcoin144: same rule, short period. asert: aserti3-style (float).
damped: Zcash/DigiShield-style averaging, the integer rule implemented in Qilvano Core.
A simulation informs the choice; it does not prove security.
"""
import json, math, random, statistics, sys

T, WINDOW, DAMP, MAX_UP, MAX_DOWN = 60, 17, 4, 16, 32
LIMIT = 0x0FFFFF << 8 * (0x1E - 3)
SPACE = 1 << 256


def stored(t):
    """The target as a block header keeps it (nBits): three significant bytes, rounded down."""
    t = int(t); size = (t.bit_length() + 7) // 8
    if (t >> 8 * (size - 3)) & 0x800000:  # the top bit is a sign
        size += 1
    return t >> 8 * (size - 3) << 8 * (size - 3)


class Chain:
    def __init__(self, first):
        self.t, self.x = [0], [first]

    def add(self, dt, tgt):
        self.t.append(self.t[-1] + dt); self.x.append(int(tgt))

    def mtp(self, i):
        w = sorted(self.t[max(0, i - 10):i + 1])
        return w[len(w) // 2]


def damped(c):
    n = len(c.x) - 1
    if n < WINDOW + 11:  # wait until both median-time windows are full
        return c.x[0]
    avg = sum(c.x[-WINDOW:]) // WINDOW
    want = WINDOW * T
    span = c.mtp(n) - c.mtp(n - WINDOW)
    diff = span - want
    span = want + (abs(diff) // DAMP) * (1 if diff >= 0 else -1)  # C++ truncation
    span = min(max(span, want * (100 - MAX_UP) // 100), want * (100 + MAX_DOWN) // 100)
    return min(avg // want * span, LIMIT)


def bitcoin(period):
    def rule(c):
        n = len(c.x)
        if n % period:
            return c.x[-1]
        span = min(max(c.t[-1] - c.t[n - period], period * T // 4), period * T * 4)
        return min(c.x[-1] * span // (period * T), LIMIT)
    return rule


def asert(c):
    e = (c.t[-1] - T * (len(c.t) - 1)) / 3600
    lg = math.log2(c.x[0]) + e
    return LIMIT if lg >= math.log2(LIMIT) else int(2 ** (lg - 200)) << 200


BASE = 1e9  # hashes per second
SCENARIOS = {
    "steady": lambda i, easy: 1,
    "arrival_x20": lambda i, easy: 20 if i > 3000 else 1,
    "departure_x20": lambda i, easy: 1 / 20 if i > 3000 else 1,
    "hopping_x10": lambda i, easy: 10 if easy else 1,
}


def run(rule, power, seed, blocks=5000, gap=0, lie=0, ahead=7200):
    rnd, start = random.Random(seed), int(SPACE / (BASE * T))
    c, real, clock = Chain(start), [], 0.0
    for i in range(1, blocks + 1):
        tgt = stored(rule(c))
        dt = rnd.expovariate(BASE * power(i, tgt > start) * tgt / SPACE)
        if gap and i == 3000:
            dt += gap
        real.append(dt); clock += dt
        # A lying miner (share `lie`) stamps blocks `ahead` seconds in the future, the most that nodes accept.
        stamp = int(clock) + (ahead if rnd.random() < lie else 0)
        c.x.append(tgt); c.t.append(max(stamp, c.mtp(len(c.t) - 1) + 1))
        if sum(real[-50:]) > 50 * 86400 * 30:
            break
    tail = real[3000:]
    settle = next((k for k in range(0, len(tail) - 100, 10) if 40 < statistics.mean(tail[k:k + 100]) < 90), None)
    return {"mean_s": round(statistics.mean(real[500:]), 1), "worst_h": round(max(real) / 3600, 2),
            "blocks_to_recover": settle,
            "blocks_in_day_after": sum(1 for s in _cum(real[3000:]) if s < 86400)}


def _cum(v):
    s = 0
    for x in v:
        s += x
        yield s


if __name__ == "__main__":
    out = {}
    for name, rule in {"bitcoin2016": bitcoin(2016), "bitcoin144": bitcoin(144), "asert": asert, "damped": damped}.items():
        cases = {k: dict(power=p) for k, p in SCENARIOS.items()}
        cases["outage_10_days"] = dict(power=SCENARIOS["steady"], gap=864000)
        cases["future_stamps_30pct"] = dict(power=SCENARIOS["steady"], lie=0.3)  # Bitcoin's limit, two hours
        cases["future_stamps_30pct_limit_30min"] = dict(power=SCENARIOS["steady"], lie=0.3, ahead=1800)
        out[name] = {}
        for case, kw in cases.items():
            runs = [run(rule, seed=s, **kw) for s in range(5)]
            med = lambda k: (lambda v: statistics.median(v) if len(v) == 5 else "not within run")([r[k] for r in runs if r[k] is not None])
            out[name][case] = {k: med(k) for k in runs[0]}
    json.dump({"seeds": 5, "blocks": 5000, "results": out}, sys.stdout, indent=1)
    print()
