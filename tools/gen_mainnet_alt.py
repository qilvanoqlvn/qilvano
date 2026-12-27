#!/usr/bin/env python3
"""Build data for the functional test mining_mainnet.py: a short chain on the main network's parameters.

Blocks are one second apart so the difficulty rises. The expected targets come from the Python model in
difficulty_sim.py, not from the node, so the test compares two implementations. Nothing here is a real network.
Usage: gen_mainnet_alt.py PATH_TO_QILVANO_UTIL OUTPUT_JSON
"""
import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT.parent / "qilvano-core/test/functional")]
from difficulty_sim import Chain, damped  # noqa: E402
from test_framework.blocktools import create_coinbase  # noqa: E402
from test_framework.messages import CBlock, CBlockHeader, SEQUENCE_FINAL, from_hex  # noqa: E402

GENESIS, TIME, BLOCKS = "000001b097dc5ca58406f43b192c92c0925dfdcdfa2dbbe62dd18c0eb347bd1a", 1798392495, 90
SCRIPT = bytes.fromhex("76a914eadbac7f36c37e39361168b7aaee3cb24a25312d88ac")


def compact(n):
    size = (n.bit_length() + 7) // 8
    m = n >> 8 * (size - 3)
    return (m >> 8 | size + 1 << 24) if m & 0x800000 else m | size << 24


def expand(c):
    return (c & 0x7FFFFF) << 8 * ((c >> 24) - 3)


chain, prev, nonces, bits = Chain(expand(0x1E0FFFFF)), int(GENESIS, 16), [], []
for height in range(1, BLOCKS + 1):
    block = CBlock()
    block.nVersion, block.hashPrevBlock, block.nTime = 0x20000000, prev, TIME + height
    block.nBits = compact(damped(chain))
    coinbase = create_coinbase(height, script_pubkey=SCRIPT, nValue=5)
    coinbase.nLockTime, coinbase.vin[0].nSequence = 0, SEQUENCE_FINAL
    block.vtx = [coinbase]
    block.hashMerkleRoot = block.calc_merkle_root()
    out = subprocess.run([sys.argv[1], "grind", CBlockHeader(block).serialize().hex()], capture_output=True, text=True, check=True)
    header = from_hex(CBlockHeader(), out.stdout.strip())
    prev = header.hash_int
    chain.add(1, expand(block.nBits))
    nonces.append(header.nNonce)
    bits.append(f"{block.nBits:08x}")
bits.append(f"{compact(damped(chain)):08x}")
pathlib.Path(sys.argv[2]).write_text(json.dumps({"nonces": nonces, "bits": bits}) + "\n", newline="\n")
print(bits[0], "->", bits[-1], "tip", f"{prev:064x}")
