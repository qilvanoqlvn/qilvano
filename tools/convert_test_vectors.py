#!/usr/bin/env python3
"""Re-encode the Bitcoin addresses and keys of upstream tests with Qilvano's prefixes.

Written without any Qilvano or Bitcoin Core C++ code, so the converted vectors stay an independent check:
the payload (hash, key, chain code) is kept bit for bit, only the network prefix and the checksum change.
Usage: convert_test_vectors.py [--write] --test-net {test,regtest} FILE...
Strings with a bad checksum are test cases about bad checksums: they are listed, never changed.
"""
import argparse, hashlib, json, pathlib, re, sys

NETS = json.loads((pathlib.Path(__file__).parent / "networks.json").read_text("utf-8"))
B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
B32 = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
EXT = {"main": ("0451561e", "045156e4"), "test": ("045451cf", "04545194"), "regtest": ("045251cf", "04525194")}


def sha2(b):
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


def b58check_decode(s):
    n = 0
    for c in s:
        n = n * 58 + B58.index(c)
    raw = b"\0" * (len(s) - len(s.lstrip("1"))) + n.to_bytes((n.bit_length() + 7) // 8, "big")
    return raw[:-4] if len(raw) > 4 and sha2(raw[:-4])[:4] == raw[-4:] else None


def b58check_encode(b):
    b += sha2(b)[:4]
    n, out = int.from_bytes(b, "big"), ""
    while n:
        n, r = divmod(n, 58)
        out = B58[r] + out
    return "1" * (len(b) - len(b.lstrip(b"\0"))) + out


def polymod(values):
    chk = 1
    for v in values:
        top = chk >> 25
        chk = (chk & 0x1FFFFFF) << 5 ^ v
        for i, g in enumerate((0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3)):
            chk ^= g if top >> i & 1 else 0
    return chk


def expand(hrp):
    return [ord(c) >> 5 for c in hrp] + [0] + [ord(c) & 31 for c in hrp]


def bech32_convert(s, hrp):
    """Return s with another prefix and the same checksum kind (bech32 or bech32m), or None if s is not valid."""
    low = s.lower()
    old, data = low.rsplit("1", 1)
    values = [B32.index(c) for c in data]
    const = polymod(expand(old) + values)
    if const not in (1, 0x2BC830A3):
        return None
    chk = polymod(expand(hrp) + values[:-6] + [0] * 6) ^ const
    out = hrp + "1" + "".join(B32[v] for v in values[:-6] + [chk >> 5 * (5 - i) & 31 for i in range(6)])
    return out.upper() if s.isupper() else out


def prefixes(test_net):
    m, t = NETS["main"], NETS[test_net]
    one = lambda n: bytes([n])
    table = {(b"\x00", 21): one(m["pubkey"]), (b"\x05", 21): one(m["scripthash"]),
             (b"\x6f", 21): one(t["pubkey"]), (b"\xc4", 21): one(t["scripthash"])}
    for size in (33, 34):  # private keys, uncompressed and compressed
        table[b"\x80", size], table[b"\xef", size] = one(m["secret"]), one(t["secret"])
    for old, net, i in (("0488b21e", "main", 0), ("0488ade4", "main", 1), ("043587cf", test_net, 0), ("04358394", test_net, 1)):
        table[bytes.fromhex(old), 78] = bytes.fromhex(EXT[net][i])
    return table


def convert_checksums(text, test_net):
    """Map each valid descriptor checksum of text to the checksum of the converted descriptor."""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "qilvano-core/test/functional"))
    from test_framework.descriptors import descsum_check, descsum_create
    out = {}
    for m in re.finditer(r"""(?:"([ -!#-~]+)|'([^'\n]+))#([a-z0-9]{8})(?=["'])""", text):
        desc, old = m[1] or m[2], m[3]
        if desc.isascii() and descsum_check(f"{desc}#{old}", require=False):
            out[old] = descsum_create(convert(desc, test_net))[-8:]
    return out


def convert(text, test_net, log=lambda *a: None):
    table = prefixes(test_net)

    def b58(m):
        s = m.group()
        raw = b58check_decode(s)
        if raw is None:
            if re.match("[xt](pub|prv)", s) or len(s) in (51, 52) and s[0] in "5KLc9":
                log("bad checksum, kept", s)
            return s
        for (old, size), new in table.items():
            if len(raw) == size and raw.startswith(old):
                log("converted", s)
                return b58check_encode(new + raw[len(old):])
        return s

    def b32(m):
        s = m.group()
        hrp = {"bc": NETS["main"]["hrp"], "tb": NETS["test"]["hrp"], "bcrt": NETS["regtest"]["hrp"]}[s.lower().rsplit("1", 1)[0]]
        new = bech32_convert(s, hrp)
        log("converted" if new else "bad checksum, kept", s)
        return new or s

    text = re.sub(r"(?<![0-9A-Za-z])(?:bc|tb|bcrt)1[%s]{14,87}(?![0-9A-Za-z])" % B32, b32, text)
    text = re.sub(r"(?<![0-9A-Za-z])(?:BC|TB|BCRT)1[%s]{14,87}(?![0-9A-Za-z])" % B32.upper(), b32, text)
    return re.sub(r"(?<![0-9A-Za-z])[%s]{25,112}(?![0-9A-Za-z])" % B58, b58, text)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--write", action="store_true"); p.add_argument("--test-net", choices=["test", "regtest"], required=True)
    p.add_argument("files", nargs="+", type=pathlib.Path)
    a = p.parse_args()
    for f in a.files:
        seen = []
        old = f.read_bytes().decode("utf-8")
        new = convert(old, a.test_net, lambda *x: seen.append(x))
        for a_sum, b_sum in convert_checksums(old, a.test_net).items():
            print("    descriptor checksum", a_sum, "->", b_sum)
            new = new.replace(a_sum, b_sum)
        print(f"{f}: {sum(k == 'converted' for k, _ in seen)} converted")
        for k, s in seen:
            if k != "converted":
                print("   ", k, s[:60])
        if a.write and new != old:
            f.write_bytes(new.encode("utf-8"))


if __name__ == "__main__":
    main()
