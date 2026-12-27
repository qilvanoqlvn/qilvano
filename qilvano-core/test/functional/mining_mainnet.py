#!/usr/bin/env python3
# Copyright (c) 2025-present The Bitcoin Core developers
# Distributed under the MIT software license, see the accompanying
# file COPYING or http://www.opensource.org/licenses/mit-license.php.
"""Test mining on an alternate mainnet

Test mining related RPCs that involve difficulty adjustment, which
regtest doesn't have.

It uses a short chain on the parameters of Qilvano's main network, built by
tools/gen_mainnet_alt.py. Blocks are one second apart, so the difficulty, which is
adjusted at every block, must rise. The expected targets come from an independent
Python model of the rule. See data/README.md.

"""

from test_framework.test_framework import BitcoinTestFramework
from test_framework.util import (
    assert_equal,
    assert_greater_than,
)
from test_framework.blocktools import (
    create_coinbase,
    target_str,
)

from test_framework.messages import (
    CBlock,
    SEQUENCE_FINAL,
    uint256_from_compact,
)

import json
import os

TIME_MAIN_GENESIS = 1798392495
# See data/README.md
COINBASE_SCRIPT_PUBKEY="76a914eadbac7f36c37e39361168b7aaee3cb24a25312d88ac"

class MiningMainnetTest(BitcoinTestFramework):

    def set_test_params(self):
        self.num_nodes = 1
        self.setup_clean_chain = True
        self.chain = "" # main

    def add_options(self, parser):
        parser.add_argument(
            '--datafile',
            default='data/mainnet_alt.json',
            help='Block data file (default: %(default)s)',
        )

    def build(self, height, prev_hash, blocks):
        block = CBlock()
        block.nVersion = 0x20000000
        block.hashPrevBlock = int(prev_hash, 16)
        block.nTime = TIME_MAIN_GENESIS + height
        block.nBits = int(blocks['bits'][height - 1], 16)
        block.nNonce = blocks['nonces'][height - 1]
        block.vtx = [create_coinbase(height=height, script_pubkey=bytes.fromhex(COINBASE_SCRIPT_PUBKEY), nValue=5)]
        # The alternate mainnet chain was mined with non-timelocked coinbase txs.
        block.vtx[0].nLockTime = 0
        block.vtx[0].vin[0].nSequence = SEQUENCE_FINAL
        block.hashMerkleRoot = block.calc_merkle_root()
        return block

    def mine(self, height, prev_hash, blocks, node):
        self.log.debug(f"height={height}")
        block = self.build(height, prev_hash, blocks)
        block_hex = block.serialize(with_witness=False).hex()
        self.log.debug(block_hex)
        assert_equal(node.submitblock(block_hex), None)
        prev_hash = node.getbestblockhash()
        assert_equal(prev_hash, block.hash_hex)
        return prev_hash


    def run_test(self):
        node = self.nodes[0]
        # Clear disk space warning
        node.stderr.seek(0)
        node.stderr.truncate()
        self.log.info("Load alternative mainnet blocks")
        path = os.path.join(os.path.dirname(os.path.realpath(__file__)), self.options.datafile)
        prev_hash = genesis_hash = node.getbestblockhash()
        with open(path) as f:
            blocks = json.load(f)
        n_blocks = len(blocks['nonces'])
        assert_equal(len(blocks['bits']), n_blocks + 1)

        def check(info, bits):
            assert_equal(info['bits'], bits)
            assert_equal(info['target'], target_str(uint256_from_compact(int(bits, 16))))

        self.log.info("Check the target after every block with getmininginfo")
        for height in range(1, n_blocks + 1):
            check(node.getmininginfo()['next'], blocks['bits'][height - 1])
            prev_hash = self.mine(height, prev_hash, blocks, node)
            check(node.getmininginfo(), blocks['bits'][height - 1])
        assert_equal(node.getblockcount(), n_blocks)

        self.log.info("Check that the difficulty rose")
        mining_info = node.getmininginfo()
        assert_equal(mining_info['next']['height'], n_blocks + 1)
        check(mining_info['next'], blocks['bits'][n_blocks])
        assert_greater_than(mining_info['next']['difficulty'], 2 * node.getblock(genesis_hash)['difficulty'])

        self.log.info("A block that keeps an old, easier target is refused")
        # Its hash meets the easy target it claims, so only the difficulty rule can refuse it.
        easy = dict(blocks, bits=blocks['bits'][:1] * (n_blocks + 1), nonces=blocks['nonces'] + [0])
        block = self.build(n_blocks + 1, prev_hash, easy)
        block.solve()
        assert_equal(node.submitblock(block.serialize(with_witness=False).hex()), "bad-diffbits")

        self.log.info("getblock RPC should show historical target")
        check(node.getblock(node.getblockhash(1)), blocks['bits'][0])


if __name__ == '__main__':
    MiningMainnetTest(__file__).main()
