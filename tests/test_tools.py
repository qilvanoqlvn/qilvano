"""Known-answer and consistency tests: python -m unittest discover -s tests"""
import json, pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "tools"))
import convert_test_vectors as c, difficulty_sim as d, emission as e, gen_unit_vectors as v, genesis as g

SATOSHI = "4104678afdb0fe5548271967f1a67130b7105cd6a828e03909a67962e0ea1f61deb649f6bc3f4cef38c4f35504e51ec112de5c384df7ba0b8d578a4c702b6bf11d5fac"


class Genesis(unittest.TestCase):
    def btc(self, **kw):
        return g.check({"message": "The Times 03/Jan/2009 Chancellor on brink of second bailout for banks",
                        "script": SATOSHI, "reward": 50 * e.COIN, **kw})

    def test_reproduces_bitcoin_blocks(self):
        root = "4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b"
        self.assertEqual(self.btc(time=1231006505, bits="1d00ffff", nonce=2083236893),
                         ("000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f", root))
        self.assertEqual(self.btc(time=1296688602, bits="207fffff", nonce=2),
                         ("0f9188f13cb7b2c71f2a335e3a4fc328bf5beb436012afca590b1a11466e2206", root))

    def test_rejects_wrong_nonce(self):
        with self.assertRaises(AssertionError):
            self.btc(time=1231006505, bits="1d00ffff", nonce=1)

    def test_networks_are_valid_and_distinct(self):
        nets = json.loads(g.NETWORKS.read_text("utf-8"))
        for net in nets.values():
            self.assertEqual(g.check(net), (net["hash"], net["merkle"]))
            self.assertEqual(net["script"], "6a")  # OP_RETURN: unspendable
        for key in ("hash", "merkle", "magic", "p2p", "rpc", "hrp", "pubkey", "scripthash", "secret"):
            self.assertEqual(len({n[key] for n in nets.values()}), 3, key)
        bitcoin = {"f9beb4d9", "0b110907", "1c163f28", "0a03cf40", "fabfb5da"}
        self.assertFalse(bitcoin & {n["magic"] for n in nets.values()})


class Emission(unittest.TestCase):
    def test_bruteforce_matches_closed_form(self):
        total = 0
        for h in range(1, 5001):
            total += e.subsidy(h, 5 * e.COIN, 150)
            if h % 149 < 3:
                self.assertEqual(total, e.supply_through(h, 5 * e.COIN, 150))

    def test_cap_and_halving_edges(self):
        s = lambda h: e.subsidy(h, 5 * e.COIN, 2_100_000)
        self.assertEqual((s(1), s(2_099_999), s(2_100_000)), (5 * e.COIN, 5 * e.COIN, 5 * e.COIN // 2))
        self.assertLessEqual(e.supply_through(10**9, 5 * e.COIN, 2_100_000), e.CAP)


class Difficulty(unittest.TestCase):
    def test_steady_state_keeps_target(self):
        chain = d.Chain(d.LIMIT >> 8)
        for _ in range(200):
            chain.add(d.T, d.damped(chain))
        self.assertAlmostEqual(d.damped(chain) / (d.LIMIT >> 8), 1, places=3)

    def test_target_never_exceeds_limit(self):
        chain = d.Chain(d.LIMIT)
        for _ in range(100):
            chain.add(100_000, d.damped(chain))
        self.assertLessEqual(d.damped(chain), d.LIMIT)


class Vectors(unittest.TestCase):
    """The converters must reproduce Bitcoin's published results before Qilvano's are trusted."""
    def test_known_encodings_round_trip(self):
        addr = "1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2"
        self.assertEqual(c.b58check_encode(c.b58check_decode(addr)), addr)
        for addr in ("BC1QW508D6QEJXTDG4Y5R3ZARVARY0C5XW7KV8F3T4",
                     "bc1p0xlxvlhemja6c4dqv22uapctqupfhlxm9h8z3k2e72q4k9hcz7vqzk5jj0"):
            self.assertEqual(c.bech32_convert(addr, "bc"), addr)

    def test_bad_checksums_are_never_repaired(self):
        for bad in ("1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN3", "bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t5"):
            self.assertEqual(c.convert(bad, "regtest"), bad)

    def test_message_signatures(self):
        self.assertTrue(v.messages()["address"].startswith("Q"))  # asserts Bitcoin's vectors first


if __name__ == "__main__":
    unittest.main()
