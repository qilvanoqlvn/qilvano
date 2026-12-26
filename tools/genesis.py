#!/usr/bin/env python3
"""Reproducible genesis builder / verifier. Standard library only.

  genesis.py mine NAME    search the nonce for a network in tools/networks.json
  genesis.py verify       re-derive and check every recorded genesis block
"""
import hashlib, json, pathlib, struct, sys

NETWORKS = pathlib.Path(__file__).with_name("networks.json")
dsha = lambda b: hashlib.sha256(hashlib.sha256(b).digest()).digest()


def target(bits):
    size, word = bits >> 24, bits & 0x7FFFFF
    assert not bits & 0x800000, "negative target"
    return word >> 8 * (3 - size) if size <= 3 else word << 8 * (size - 3)


def push(data):
    assert len(data) <= 255
    return (bytes([len(data)]) if len(data) < 76 else b"\x4c" + bytes([len(data)])) + data


def merkle_root(message, script, reward):
    script_sig = bytes.fromhex("04ffff001d0104") + push(message.encode())
    assert len(script_sig) <= 100, "coinbase scriptSig exceeds the 100-byte consensus limit"
    tx = (struct.pack("<i", 1) + b"\x01" + bytes(32) + b"\xff" * 4 + bytes([len(script_sig)]) + script_sig
          + b"\xff" * 4 + b"\x01" + struct.pack("<q", reward) + bytes([len(script)]) + script + bytes(4))
    return dsha(tx)


def header(root, time, bits, nonce):
    return struct.pack("<i32s32sIII", 1, bytes(32), root, time, bits, nonce)


def mine(root, time, bits):
    base, limit = hashlib.sha256(header(root, time, bits, 0)[:64]), target(bits)
    tail, sha = header(root, time, bits, 0)[64:76], hashlib.sha256
    for nonce in range(1 << 32):
        h = base.copy(); h.update(tail + nonce.to_bytes(4, "little"))
        if int.from_bytes(sha(h.digest()).digest(), "little") <= limit:
            return nonce
    raise SystemExit("nonce space exhausted; change the timestamp")


def check(net):
    bits = int(net["bits"], 16)
    root = merkle_root(net["message"], bytes.fromhex(net["script"]), net["reward"])
    digest = dsha(header(root, net["time"], bits, net["nonce"]))
    assert int.from_bytes(digest, "little") <= target(bits), "proof of work invalid"
    return digest[::-1].hex(), root[::-1].hex()


if __name__ == "__main__":
    nets = json.loads(NETWORKS.read_text("utf-8"))
    if sys.argv[1:2] == ["mine"]:
        net = nets[sys.argv[2]]
        root = merkle_root(net["message"], bytes.fromhex(net["script"]), net["reward"])
        net["nonce"] = mine(root, net["time"], int(net["bits"], 16))
        net["hash"], net["merkle"] = check(net)
        NETWORKS.write_text(json.dumps(nets, indent=1) + "\n", "utf-8", newline="\n")
        print(sys.argv[2], net["nonce"], net["hash"])
    elif sys.argv[1:] == ["verify"]:
        for name, net in nets.items():
            assert check(net) == (net["hash"], net["merkle"]), name
            print("OK", name, net["hash"])
    else:
        raise SystemExit(__doc__)
