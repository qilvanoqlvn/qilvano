#!/usr/bin/env python3
"""Recompute the upstream unit test vectors that depend on the network magic or the message prefix.

Uses the slow, independent Python cryptography of test/functional/test_framework, not the C++ code under test.
Every method is first checked against the unchanged upstream (Bitcoin) vectors.
Usage: gen_unit_vectors.py UPSTREAM_BIP324_TESTS_CPP [OUTPUT_CPP]   (the input is the file as published upstream)
"""
import base64, hashlib, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "qilvano-core/test/functional"))
from test_framework.crypto import secp256k1  # noqa: E402
from test_framework.crypto.bip324_cipher import FSChaCha20Poly1305  # noqa: E402
from test_framework.crypto.chacha20 import FSChaCha20  # noqa: E402
from test_framework.crypto.ellswift import ellswift_ecdh_xonly  # noqa: E402
from test_framework.crypto.hkdf import hkdf_sha256  # noqa: E402
from test_framework.crypto.ripemd160 import ripemd160  # noqa: E402
from test_framework.key import TaggedHash, rfc6979_nonce  # noqa: E402
from convert_test_vectors import NETS, b58check_encode, sha2  # noqa: E402

BITCOIN, QILVANO = bytes.fromhex("f9beb4d9"), bytes.fromhex(NETS["main"]["magic"])
N, G = secp256k1.GE.ORDER, secp256k1.G


def bip324(magic, idx, priv, ours, theirs, initiating, contents, multiply, aad, ignore):
    order = ours + theirs if initiating else theirs + ours
    secret = TaggedHash("bip324_ellswift_xonly_ecdh", order + ellswift_ecdh_xonly(theirs, priv))
    k = lambda name: hkdf_sha256(salt=b"bitcoin_v2_shared_secret" + magic, ikm=secret, info=name, length=32)
    side, term = b"initiator" if initiating else b"responder", k(b"garbage_terminators")
    length, packet = FSChaCha20(k(side + b"_L")), FSChaCha20Poly1305(k(side + b"_P"))
    for _ in range(idx):
        length.crypt(bytes(3)); packet.encrypt(b"", b"")
    contents *= multiply
    out = length.crypt(len(contents).to_bytes(3, "little")) + packet.encrypt(aad, bytes([ignore << 7]) + contents)
    a, b = (term[:16], term[16:]) if initiating else (term[16:], term[:16])
    return a, b, k(b"session_id"), out


def bip324_file(text):
    def one(m):
        a = [x.strip().strip('"') for x in m.group(1).split(",\n")]
        if len(a) != 14 or not a[0].isdigit():
            return m.group()
        h = bytes.fromhex
        args = (int(a[0]), h(a[1]), h(a[2]), h(a[3]), a[4] == "true", h(a[5]), int(a[6]), h(a[7]), a[8] == "true")
        for magic in (BITCOIN, QILVANO):
            g1, g2, sid, out = bip324(magic, *args)
            new = [g1.hex(), g2.hex(), sid.hex(), out.hex() if a[12] else "", out[-len(a[13]) // 2:].hex() if a[13] else ""]
            if magic == BITCOIN:
                assert new == a[9:], f"upstream vector {a[0]} not reproduced"
        print("bip324 vector", a[0], "reproduced and recomputed", flush=True)
        s = m.group()
        for old, val in zip(a[9:], new):
            assert not old or s.count(f'"{old}"') == 1
            s = s.replace(f'"{old}"', f'"{val}"') if old else s
        return s
    return re.sub(r"    TestBIP324PacketVector\(\n(.*?)\);", one, text, flags=re.S)


def message_hash(prefix, message):
    return sha2(bytes([len(prefix)]) + prefix + bytes([len(message)]) + message)


def sign(secret, digest):
    """Compact signature of a compressed key, RFC 6979 nonce, low s."""
    d, z = int.from_bytes(secret, "big"), int.from_bytes(digest, "big")
    k = int.from_bytes(rfc6979_nonce(secret + digest), "big")
    R = k * G
    r, odd = int(R.x) % N, not R.y.is_even()
    s = pow(k, -1, N) * (z + d * r) % N
    if s > N // 2:
        s, odd = N - s, not odd
    return base64.b64encode(bytes([31 + odd]) + r.to_bytes(32, "big") + s.to_bytes(32, "big")).decode()


def recover(sig, digest, version):
    raw = base64.b64decode(sig)
    rec, r, s = raw[0] - 27, int.from_bytes(raw[1:33], "big"), int.from_bytes(raw[33:], "big")
    R = secp256k1.GE.lift_x(r + (N if rec & 2 else 0))
    if R.y.is_even() == bool(rec & 1):
        R = -R
    inv = pow(r, -1, N)
    Q = secp256k1.GE.mul((s * inv % N, R), (-int.from_bytes(digest, "big") * inv % N, G))
    pub = Q.to_bytes_compressed() if rec & 4 else Q.to_bytes_uncompressed()
    return b58check_encode(bytes([version]) + ripemd160(hashlib.sha256(pub).digest()))


def messages():
    key = bytes.fromhex("D97F5108F11CDA6EEEBAAA420FEF0726B1F898060B98489FA3098463C0032866")
    fixed = "IIcaIENoYW5jZWxsb3Igb24gYnJpbmsgb2Ygc2Vjb25kIGJhaWxvdXQgZm9yIGJhbmtzIAaHRtbCeDZINyavx14="
    btc, qil = b"Bitcoin Signed Message:\n", b"Qilvano Signed Message:\n"
    assert sign(key, message_hash(btc, b"Trust no one")) == "IPojfrX2dfPnH26UegfbGQQLrdK844DlHq5157/P6h57WyuS/Qsl+h/WSVGDF4MUi4rWSswW38oimDYfNNUBUOk="
    assert recover(fixed, message_hash(btc, b"Trust me"), 0) == "11canuhp9X2NocwCq7xNrQYTmUgZAnLK3"
    sig, h = sign(key, message_hash(qil, b"Trust no one")), message_hash(qil, b"Trust no one")
    ver = NETS["main"]["pubkey"]
    return {"signature": sig, "address": recover(sig, h, ver), "address of the fixed signature": recover(fixed, message_hash(qil, b"Trust me"), ver)}


def damped_vectors(heights=(27, 28, 40, 99, 130, 159, 190, 215, 260)):
    """Difficulty after each height, from the Python model, for the chain built in pow_tests.cpp."""
    from difficulty_sim import Chain, damped

    def compact(n):
        size = (n.bit_length() + 7) // 8
        m = n >> 8 * (size - 3) if size > 3 else n << 8 * (3 - size)
        return (m >> 8 | size + 1 << 24) if m & 0x800000 else m | size << 24

    expand, out, x = lambda c: (c & 0x7FFFFF) << 8 * ((c >> 24) - 3), {}, 1
    chain = Chain(expand(0x1B0FFFFF))
    for h in range(max(heights) + 1):
        bits = compact(damped(chain))  # target required after block h
        if h in heights:
            out[h] = f"0x{bits:08x}"
        x = (x * 1103515245 + 12345) % 2**31
        gap = (x >> 16) % 151 - 15 if h < 100 else 1 if h < 160 else 600
        chain.add(gap, expand(bits))
    return out


if __name__ == "__main__":
    print(json.dumps(damped_vectors()), flush=True)
    print(json.dumps(messages(), indent=1), flush=True)
    new = bip324_file(pathlib.Path(sys.argv[1]).read_bytes().decode())
    if len(sys.argv) > 2:
        pathlib.Path(sys.argv[2]).write_bytes(new.encode())
