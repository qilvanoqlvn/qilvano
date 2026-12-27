#!/usr/bin/env python3
"""Qilvano Miner (experimental): real proof of work done by the CPU of your Qilvano node.

The node searches the nonces through generatetoaddress; one thread is used.
Blocks found on regtest are instant and are not representative of real mining.
Stop with Ctrl+C.
"""
import argparse, time
from qilvanorpc import Node, RPCError


def mine(node, address, blocks=0, tries=2_000_000, log=print):
    if not node.validateaddress(address)["isvalid"]:
        raise SystemExit("This address is not valid on this Qilvano network.")
    found, hashes, started = 0, 0, time.time()
    while not blocks or found < blocks:
        try:
            chain = node.getblockchaininfo()
            if chain["headers"] - chain["blocks"] > 10:  # blocks found on an old end of the chain would be lost
                log(f"Receiving the chain first: block {chain['blocks']} of {chain['headers']}")
                time.sleep(5)
                continue
            result = node.generatetoaddress(1, address, tries)
        except (OSError, RPCError) as error:
            log(f"Node unavailable ({error}); retrying in 5 s")
            time.sleep(5)
            continue
        if result:
            block = node.getblock(result[0], 2)
            found, hashes = found + 1, hashes + block["nonce"] + 1
            reward = block["tx"][0]["vout"][0]["value"]
            log(f"Block {block['height']} found: {result[0]} reward {reward} QLVN (spendable after 100 blocks)")
        else:
            hashes += tries
        log(f"{hashes / max(time.time() - started, 0.001) / 1e6:.2f} MH/s, {found} block(s) found")
    return found


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("address"); p.add_argument("--network", choices=["main", "testnet", "regtest"], default="main")
    p.add_argument("--datadir"); p.add_argument("--rpcport", type=int); p.add_argument("--blocks", type=int, default=0)
    a = p.parse_args()
    try:
        mine(Node(a.network, a.datadir, a.rpcport), a.address, a.blocks)
    except KeyboardInterrupt:
        print("Stopped.")
