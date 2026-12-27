#!/usr/bin/env python3
"""End-to-end tests on real Qilvano nodes. Usage: integration.py <folder containing qilvanod>"""
import json, os, pathlib, shutil, socket, struct, subprocess, sys, tempfile, threading, time, unittest, urllib.error, urllib.request
from decimal import Decimal as D
ROOT = pathlib.Path(__file__).parents[1]
sys.path[:0] = [str(ROOT / "apps"), str(ROOT / "tools")]
import difficulty_sim, emission, genesis, qilvano_explorer, qilvano_miner
from qilvanorpc import Node, RPCError

BIN = pathlib.Path(sys.argv.pop(1)).resolve()
EXE = ".exe" if sys.platform == "win32" else ""
NETS = json.loads(genesis.NETWORKS.read_text("utf-8"))


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait(check, seconds=40):
    end = time.time() + seconds
    while time.time() < end:
        try:
            if check():
                return
        except (OSError, RPCError, ValueError):
            pass
        time.sleep(0.1)
    raise AssertionError("timed out")


class Daemon:
    def __init__(self, network="regtest", args=()):
        self.dir = pathlib.Path(tempfile.mkdtemp(prefix="qilvano-test-"))
        self.network, self.p2p, self.rpcport, self.args = network, free_port(), free_port(), list(args)
        self.rpc = Node(network, self.dir, self.rpcport)
        self.start()

    def wallet(self, name):
        return Node(self.network, self.dir, self.rpcport, name)

    def start(self):
        self.proc = subprocess.Popen(
            [BIN / f"qilvanod{EXE}", f"-{self.network}" if self.network != "main" else "-chain=main", f"-datadir={self.dir}", f"-bind=127.0.0.1:{self.p2p}",
             f"-rpcport={self.rpcport}", "-listenonion=0", "-dnsseed=0", "-txindex=1", "-fallbackfee=0.0001",
             "-dbcache=8", "-par=1", *self.args], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        wait(lambda: self.rpc.getblockcount() >= 0)

    def stop(self):
        self.rpc.stop()
        self.proc.wait(60)
        self.proc.stderr.close()

    def kill(self):
        self.proc.kill(); self.proc.wait(30); self.proc.stderr.close()

    def connect(self, other):
        self.rpc.addnode(f"127.0.0.1:{other.p2p}", "add")

    def close(self):
        if self.proc.poll() is None:
            self.stop()
        shutil.rmtree(self.dir, ignore_errors=True)


def synced(*nodes):
    wait(lambda: len({n.rpc.getbestblockhash() for n in nodes}) == 1)


class Regtest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.nodes = []
        for _ in range(3):
            cls.nodes.append(Daemon())
            cls.addClassCleanup(cls.nodes[-1].close)
        a, b, c = cls.nodes
        b.connect(a); c.connect(a); c.connect(b)
        a.rpc.createwallet("alice"); b.rpc.createwallet("bob")
        cls.alice, cls.bob = a.wallet("alice"), b.wallet("bob")
        cls.miner = cls.alice.getnewaddress()
        a.rpc.generatetoaddress(110, cls.miner)
        synced(*cls.nodes)

    def test_01_identity(self):
        a = self.nodes[0]
        self.assertEqual(a.rpc.getblockhash(0), NETS["regtest"]["hash"])
        self.assertTrue(self.miner.startswith("rqlvn1"))
        self.assertTrue(a.rpc.getnetworkinfo()["subversion"].startswith("/Qilvano:"))
        for foreign in ("bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4", "bcrt1qw508d6qejxtdg4y5r3zarvary0c5xw7kygt080",
                        "1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2"):
            self.assertFalse(a.rpc.validateaddress(foreign)["isvalid"])

    def test_02_payment_fee_and_confirmation(self):
        a, b, _ = self.nodes
        txid = self.alice.sendtoaddress(self.bob.getnewaddress(), "12.34567891")
        wait(lambda: txid in b.rpc.getrawmempool())
        self.assertEqual(D(self.bob.getbalances()["mine"]["untrusted_pending"]), D("12.34567891"))
        fee = -D(self.alice.gettransaction(txid)["fee"])
        self.assertGreater(fee, 0)
        block = a.rpc.generatetoaddress(1, self.miner)[0]
        synced(*self.nodes)
        self.assertEqual(D(self.bob.getbalance()), D("12.34567891"))
        self.assertEqual(self.bob.gettransaction(txid)["confirmations"], 1)
        reward = D(a.rpc.getblock(block, 2)["tx"][0]["vout"][0]["value"])
        self.assertEqual(reward, 5 + fee)

    def test_03_double_spend_and_bad_blocks_rejected(self):
        a = self.nodes[0]
        coin = self.alice.listunspent(1)[0]
        value = D(coin["amount"]) - D("0.001")
        signed = []
        for _ in range(2):
            raw = a.rpc.createrawtransaction([{"txid": coin["txid"], "vout": coin["vout"], "sequence": 0xFFFFFFFF}],
                                             {self.alice.getnewaddress(): str(value)})
            signed.append(self.alice.signrawtransactionwithwallet(raw)["hex"])
        a.rpc.sendrawtransaction(signed[0])
        with self.assertRaises(RPCError):
            a.rpc.sendrawtransaction(signed[1])
        height = a.rpc.getblockcount()
        with self.assertRaises(RPCError):  # both conflicting spends inside one block
            a.rpc.generateblock(self.miner, signed)
        self.assertEqual(a.rpc.getblockcount(), height)
        # An inflated output must also be refused.
        raw = a.rpc.createrawtransaction([{"txid": coin["txid"], "vout": coin["vout"]}], {self.miner: "999"})
        with self.assertRaises(RPCError):
            a.rpc.generateblock(self.miner, [self.alice.signrawtransactionwithwallet(raw)["hex"]])
        self.assertEqual(a.rpc.getblockcount(), height)

    def test_04_inflated_reward_rejected(self):
        a = self.nodes[0]
        a.rpc.generatetoaddress(1, self.miner)
        block = bytearray.fromhex(a.rpc.generateblock(self.miner, [], False)["hex"])
        amount = struct.pack("<q", 5 * emission.COIN)
        self.assertEqual(block.count(amount), 1)
        at = block.index(amount)
        block[at:at + 8] = struct.pack("<q", 5 * emission.COIN + 1)
        block[36:68] = self.coinbase_txid(bytes(block[81:]))
        self.assertEqual(a.rpc.submitblock(self.solve(block)), "bad-cb-amount")

    def test_04b_block_time_too_far_ahead_rejected(self):
        a = self.nodes[0]
        for ahead, answer in ((31 * 60, "time-too-new"), (29 * 60, None)):
            block = bytearray.fromhex(a.rpc.generateblock(self.miner, [], False)["hex"])
            struct.pack_into("<I", block, 68, int(time.time()) + ahead)
            self.assertEqual(a.rpc.submitblock(self.solve(block)), answer, ahead)

    @staticmethod
    def coinbase_txid(tx):
        """Hash a one-transaction block's coinbase without its marker, flag and witness."""
        witness_len = 1 + 1 + 32
        return genesis.dsha(tx[:4] + tx[6:len(tx) - 4 - witness_len] + tx[-4:])

    @staticmethod
    def solve(block):
        limit = genesis.target(struct.unpack_from("<I", block, 72)[0])
        for nonce in range(1 << 20):
            struct.pack_into("<I", block, 76, nonce)
            if int.from_bytes(genesis.dsha(bytes(block[:80])), "little") <= limit:
                return block.hex()
        raise AssertionError("no nonce")

    def test_05_halving_and_supply(self):
        a = self.nodes[0]
        a.rpc.generatetoaddress(max(0, 301 - a.rpc.getblockcount()), self.miner)
        for height in (1, 149, 150, 299, 300):
            got = a.rpc.getblockstats(height, ["subsidy"])["subsidy"]
            self.assertEqual(got, emission.subsidy(height, 5 * emission.COIN, 150), height)
        supply = D(a.rpc.gettxoutsetinfo("none")["total_amount"])
        self.assertEqual(int(supply * emission.COIN), emission.supply_through(a.rpc.getblockcount(), 5 * emission.COIN, 150))
        synced(*self.nodes)

    def test_06_encrypted_backup_and_restore(self):
        _, b, c = self.nodes
        address = self.bob.getnewaddress()
        self.nodes[0].rpc.generatetoaddress(1, address)
        synced(*self.nodes)
        self.bob.encryptwallet("test-only-passphrase")
        with self.assertRaises(RPCError):
            self.bob.signmessage(self.bob.getnewaddress("", "legacy"), "locked")
        backup = b.dir / "bob.bak"
        self.bob.backupwallet(str(backup))
        c.rpc.restorewallet("restored", str(backup))
        self.assertEqual(c.wallet("restored").getbalances()["mine"], self.bob.getbalances()["mine"])
        self.assertTrue(c.wallet("restored").getaddressinfo(address)["ismine"])

    def test_07_crash_restart(self):
        c, height = self.nodes[2], self.nodes[2].rpc.getblockcount()
        c.kill(); c.start()
        self.assertGreaterEqual(c.rpc.getblockcount(), 0)
        c.connect(self.nodes[1])
        wait(lambda: c.rpc.getblockcount() >= height)

    def test_08_network_survives_without_first_node(self):
        a, b, c = self.nodes
        a.stop()
        b.rpc.generatetoaddress(3, self.miner)
        synced(b, c)
        a.start(); a.connect(b)
        synced(a, b, c)
        a.rpc.loadwallet("alice")

    def test_09_reorganisation_follows_most_work(self):
        a, b, c = self.nodes
        wait(lambda: a.rpc.getconnectioncount() >= 1)
        for n in (a, b, c):
            n.rpc.setnetworkactive(False)
        wait(lambda: a.rpc.getconnectioncount() == 0 and b.rpc.getconnectioncount() == 0)
        short = a.rpc.generatetoaddress(1, self.miner)[0]
        long = b.rpc.generatetoaddress(3, b.wallet("bob").getnewaddress())[-1]
        for n in (a, b, c):
            n.rpc.setnetworkactive(True)
        a.rpc.addnode(f"127.0.0.1:{b.p2p}", "onetry"); c.rpc.addnode(f"127.0.0.1:{b.p2p}", "onetry")
        synced(a, b, c)
        self.assertEqual(a.rpc.getbestblockhash(), long)
        self.assertEqual(a.rpc.getblockheader(short)["confirmations"], -1)

    def test_10_miner_and_explorer(self):
        a = self.nodes[0]
        self.assertEqual(qilvano_miner.mine(a.rpc, self.miner, blocks=2, log=lambda *_: None), 2)
        server = qilvano_explorer.serve(a.rpc, 0)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close); self.addCleanup(server.shutdown)
        url = f"http://127.0.0.1:{server.server_port}"
        get = lambda path: urllib.request.urlopen(url + path, timeout=30).read().decode()
        status = json.loads(get("/api/status"))
        self.assertEqual(status["height"], a.rpc.getblockcount())
        block = json.loads(get(f"/api/block/{status['height']}"))
        self.assertEqual(block["hash"], a.rpc.getbestblockhash())
        self.assertEqual(json.loads(get("/api/tx/" + block["tx"][0]))["confirmations"], 1)
        self.assertGreater(D(json.loads(get("/api/address/" + self.miner))["confirmed_balance"]), 0)
        self.assertIn("Qilvano Explorer", get("/search?q=1"))
        for bad in ("/block/%3Cscript%3E", "/tx/zz", "/nope"):
            with self.assertRaises(urllib.error.HTTPError) as caught:
                get(bad)
            self.assertEqual(caught.exception.code, 404)
            self.assertNotIn("<script>", caught.exception.read().decode())
            caught.exception.close()


class Isolation(unittest.TestCase):
    def test_bitcoin_networks_refuse_to_start(self):
        for flag in ("-testnet4", "-signet"):
            with tempfile.TemporaryDirectory() as d:
                r = subprocess.run([BIN / f"qilvanod{EXE}", flag, f"-datadir={d}"], capture_output=True, text=True, timeout=30)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("is not a Qilvano network", r.stderr)

    def test_networks_do_not_connect_and_bitcoin_magic_is_dropped(self):
        reg, test, main = Daemon(), Daemon("testnet"), Daemon("main")
        for n in (reg, test, main):
            self.addCleanup(n.close)
        self.assertEqual(test.rpc.getblockhash(0), NETS["test"]["hash"])
        reg.rpc.addnode(f"127.0.0.1:{test.p2p}", "onetry"); main.rpc.addnode(f"127.0.0.1:{test.p2p}", "onetry")
        for target, magic in ((reg, "fabfb5da"), (main, "f9beb4d9")):
            self.send_foreign_version(target, magic)
        time.sleep(2)
        for n in (reg, test, main):
            self.assertFalse([p for p in n.rpc.getpeerinfo() if p["version"]])

    def send_foreign_version(self, target, magic):
        with socket.create_connection(("127.0.0.1", target.p2p), 10) as s:
            s.settimeout(20)
            payload = struct.pack("<iQq", 70016, 0, int(time.time())) + bytes(26 * 2 + 8) + b"\0" + bytes(5)
            s.sendall(bytes.fromhex(magic) + b"version".ljust(12, b"\0") + struct.pack("<I", len(payload))
                      + genesis.dsha(payload)[:4] + payload)
            try:
                reply = s.recv(4096)
            except ConnectionResetError:
                reply = b""
            self.assertNotIn(b"verack", reply)


class CommandLine(unittest.TestCase):
    def test_version_and_help_work_without_a_network(self):
        for flag, text in (("-version", "Qilvano Core"), ("-help", "-testnet")):
            with tempfile.TemporaryDirectory() as d:
                r = subprocess.run([BIN / f"qilvanod{EXE}", flag, f"-datadir={d}"], capture_output=True, text=True, timeout=30)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertIn(text, r.stdout)


class Testnet(unittest.TestCase):
    network, key = "testnet", "test"

    def test_real_proof_of_work_and_difficulty(self):
        node = Daemon(self.network)
        self.addCleanup(node.close)
        node.rpc.createwallet("t")
        address = node.wallet("t").getnewaddress()
        self.assertEqual(node.rpc.getblockhash(0), NETS[self.key]["hash"])
        self.assertTrue(address.startswith(NETS[self.key]["hrp"] + "1"))
        deadline = time.time() + int(os.environ.get("MINING_SECONDS", 45))  # a build with thread checks mines slowly
        while node.rpc.getblockcount() < 34 and time.time() < deadline:
            node.rpc.generatetoaddress(1, address, 1_000_000)
        heads = [node.rpc.getblockheader(node.rpc.getblockhash(h)) for h in range(node.rpc.getblockcount() + 1)]
        self.assertGreater(len(heads), 31, "not enough blocks mined to reach the first adjustment")
        chain = difficulty_sim.Chain(genesis.target(int(heads[0]["bits"], 16)))
        chain.t[0] = heads[0]["time"]
        for h in heads[1:]:
            want, bits = difficulty_sim.damped(chain), int(h["bits"], 16)
            self.assertEqual(self.compact(want), bits, h["height"])
            self.assertLessEqual(int(h["hash"], 16), genesis.target(bits))
            chain.t.append(h["time"]); chain.x.append(genesis.target(bits))
        self.assertLess(chain.x[-1], chain.x[0], "fast blocks must raise the difficulty")
        # Nothing exists except what these blocks created: 5 QLVN each, and no reward for the first block.
        self.assertEqual(D(node.rpc.gettxoutsetinfo("none")["total_amount"]), 5 * node.rpc.getblockcount())
        self.assertEqual(node.rpc.getblock(node.rpc.getblockhash(0), 2)["tx"][0]["vout"][0]["scriptPubKey"]["type"], "nulldata")

    @staticmethod
    def compact(v):
        size = (v.bit_length() + 7) // 8
        word = v >> 8 * (size - 3)
        return ((size + 1) << 24 | word >> 8) if word & 0x800000 else (size << 24 | word)


class Main(Testnet):
    """The same on the rules of the real network, on one private node that is thrown away afterwards."""
    network = key = "main"


if __name__ == "__main__":
    unittest.main(verbosity=2)
