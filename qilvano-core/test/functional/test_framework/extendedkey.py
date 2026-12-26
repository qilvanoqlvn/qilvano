#!/usr/bin/env python3
# Copyright (c) 2026-present The Bitcoin Core developers
# Distributed under the MIT software license, see the accompanying
# file COPYING or http://www.opensource.org/licenses/mit-license.php.
"""Base classes for creating dynamic xprvs and xpubs. Only basic
functionality of BIP32 is provided here. These classes work over
the ECKey and ECPubKey classes in the key.py."""

import hashlib
import hmac
import unittest

from test_framework.address import byte_to_base58
from test_framework.crypto import secp256k1
from test_framework.key import (
    ECKey,
    ECPubKey,
    generate_privkey,
    ORDER,
)
from test_framework.script import hash160

BIP32_HARDENED = 0x80000000

def get_version(private=False, mainnet=False):
    if mainnet:
        if private:
            return bytes.fromhex("045156E4")
        return bytes.fromhex("0451561E")

    if private:
        return bytes.fromhex("04525194")
    return bytes.fromhex("045251CF")

def hardened(index):
    assert 0 <= index < BIP32_HARDENED
    return index | BIP32_HARDENED

def derive_path(key, path, path_idx_parser):
    if path in ("", "m"):
        return key
    parts = path.split("/")
    if parts[0] == "m":
        parts = parts[1:]
    for part in parts:
        index = path_idx_parser(part)
        key = key._derive(index)

    return key

class ExtendedPrivateKey:
    def __init__(self, key, chaincode, depth=0, parent_fingerprint_bytes=b"\x00\x00\x00\x00", child_num=0):
        self.key = key
        self.chaincode = chaincode
        self.depth = depth
        self.parent_fingerprint_bytes = parent_fingerprint_bytes
        self.child_num = child_num

    @classmethod
    def from_seed(cls, seed):
        I = hmac.new(b"Bitcoin seed", seed, hashlib.sha512).digest()

        secret = I[:32]
        chaincode = I[32:]

        secret_int = int.from_bytes(secret, "big")
        if secret_int == 0 or secret_int >= ORDER:
            raise ValueError("Invalid master key")

        key = ECKey()
        key.set(secret, compressed=True)

        return cls(key, chaincode)

    @classmethod
    def generate(cls):
        return cls.from_seed(generate_privkey())

    def _fingerprint(self):
        return hash160(self.key.get_pubkey().get_bytes())[:4]

    def _derive(self, index):
        if index >= BIP32_HARDENED:
            data = (b"\x00" + self.key.get_bytes() + index.to_bytes(4, "big"))
        else:
            data = (self.key.get_pubkey().get_bytes() + index.to_bytes(4, "big"))

        I = hmac.new(self.chaincode, data, hashlib.sha512).digest()
        IL = I[:32]
        IR = I[32:]

        IL_int = int.from_bytes(IL, "big")
        child_secret = (IL_int + int.from_bytes(self.key.get_bytes(), "big")) % ORDER
        # Per BIP32, if IL >= n or the child key is 0, the key is invalid. This is
        # astronomically unlikely (~1 in 2^127), so reject rather than retrying the next index.
        if IL_int >= ORDER or child_secret == 0:
            raise ValueError("Invalid BIP32 child key")

        child = ECKey()
        child.set(child_secret.to_bytes(32, 'big'), compressed=True)

        return ExtendedPrivateKey(child, IR, self.depth + 1, self._fingerprint(), index)

    def _serialize(self):
        return (bytes([self.depth]) + self.parent_fingerprint_bytes + self.child_num.to_bytes(4, "big") + self.chaincode + b"\x00" + self.key.get_bytes())

    def pubkey(self):
        return ExtendedPublicKey(self.key.get_pubkey(), self.chaincode, self.depth, self.parent_fingerprint_bytes, self.child_num)

    def derive_path(self, path):
        def path_idx_parser(part):
            if part.endswith(("h", "'")):
                return hardened(int(part[:-1]))
            return int(part)

        return derive_path(self, path, path_idx_parser)

    def to_string(self, mainnet=False):
        return byte_to_base58(self._serialize(), get_version(private=True, mainnet=mainnet))

class ExtendedPublicKey:
    def __init__(self, pubkey, chaincode, depth, parent_fingerprint_bytes, child_num):
        self.pubkey = pubkey
        self.chaincode = chaincode
        self.depth = depth
        self.parent_fingerprint_bytes = parent_fingerprint_bytes
        self.child_num = child_num

    def _fingerprint(self):
        return hash160(self.pubkey.get_bytes())[:4]

    def _derive(self, index):
        if index >= BIP32_HARDENED:
            raise ValueError("Cannot derive hardened child from xpub")

        data = (self.pubkey.get_bytes() + index.to_bytes(4, "big"))
        I = hmac.new(self.chaincode, data, hashlib.sha512).digest()
        IL = I[:32]
        IR = I[32:]

        IL_int = int.from_bytes(IL, "big")
        child_point = IL_int * secp256k1.G + self.pubkey.p
        # Per BIP32, if IL >= n or the resulting point is infinity, the key is invalid.
        if IL_int >= ORDER or child_point.infinity:
            raise ValueError("Invalid BIP32 child key")

        child_pubkey = ECPubKey()
        child_pubkey.set(child_point.to_bytes_compressed())

        return ExtendedPublicKey(child_pubkey, IR, self.depth + 1, self._fingerprint(), index)

    def _serialize(self):
        return (bytes([self.depth]) + self.parent_fingerprint_bytes + self.child_num.to_bytes(4, "big") + self.chaincode + self.pubkey.get_bytes())

    def derive_path(self, path):
        return derive_path(self, path, lambda x: int(x))

    def to_string(self, mainnet=False):
        return byte_to_base58(self._serialize(), get_version(private=False, mainnet=mainnet))

class TestFrameworkExtendedKey(unittest.TestCase):
    def test_bip32_vectors(self):
        vectors = [
            [
                "000102030405060708090a0b0c0d0e0f",
                [
                    ["m", "vAV2RP3TkTdrDTkEpj75993CkGvPzW7CnS1PptT6JBv4TjtdgdajdZGWxfFtAAic2VGK6C3BkqHLMSfnbqHdmG64QyfWZLzsxiBPMKLjJvS7MtE", "vAUY4x9oHDSWm2aFkJEwPo8zzdfEbbTH29eSavhJG8fyzVGqaLXZ4Z7Vh5ufmqqxbN9R5p39E6Ho6Me4JEdNkoRsKRZ49TafGzuWXQpa3pBaKwn"],
                    ["m/0h", "vAV2RRJskAwKJisDyLEnLtuqdK2WKKfZAWVQWVszGHJBRw5v3usv3noc5ocHwS4wSCeGoEvt88cCjoWfKbKMQrNFD3k2dDg2CftH4KyajyeZGyh", "vAUY4zRDGvjyrHhEtuNebZ1dsfmLvR1dQE8TGY8CEE46xgU7wcpjUneapEG5Z7QfLg3x62Ki6KqDpzi9GdbWhqAFPK1nM6NvCJoj3Lx8MRWndP2"],
                    ["m/0h/1", "vAV2RTUzwxVChRkHonHE59oiE3vANhefAYDhSpYprZ4zNZt8HTP3mbDv3NWXMVG138RKFKgZvxCdpWU5TXqaYCADzDEU8zdkGRf8j8HxGxF6DSV", "vAUY52bLUiHsEzaJjMR6KouWUQezynzjQFrkCro2pVpuuKGLBAKsCb4tmoAJyBsEkcmJ3jwkskHKwbCcrwLLBAL94xqieJDmfwozg5UueShV9cx"],
                    ["m/0h/1/2h", "vAV2RW6GzVK4QJbhfx5KKkD5b3xJbrXBS5ognMnW6tN9YSFZhJaAaM4Lwp4SuXUd1MvoknhxXR9ZEvHygjaL8D5R7Jg8VcCJRMu5LQ3AuYfYKLh", "vAUY55CcXF7iwsRibXDBaQJsqQh9CwsFfoSjYQ2i4q855Bdmb1Wz1LuKgEiEXD45CVCcQG3VV8FwKXmbKGUctFsg8QzZECBuktsgPmQ3jbV7Qbh"],
                    ["m/0h/1/2h/2", "vAV2RYKfpvS1anGgkRZ321RAUZ7cgfov4g7tDqfoMqtcrspB4QCXe7ki9PXNaqt5U2LEpaqf9LP89jk99vUnKdcmJhGAtrHPySinVNWLQzniPUP", "vAUY57S1MgEg8M6hfzguGfWxiurTHm9zJPkvysv1KneYPdCNx79M57bgspBACY3TcHMLsaAfd8jtNGfhsgpcyZJsr1Tp8yk6b5mWQTJttFrLLSA"],
                    ["m/0h/1/2h/2/1000000000", "vAV2Ra3SJc3FhuetGmLV8YytnG7cUuPDtAvv264Mc8Gm4xCfmXbvAY1NQVgSDhfHNwTKRzEuvhN4znHGA6V9rhdVReuiEM3d6MUVmi4hACSnqXR", "vAUY599mqMqvFUUuCLUMPD5h2crT5zjJ7tZxn8JZa52gbhasfEYjbXrM8vLDqMxQTYS4MGTD8UfguUNJU7De5QoihGcw1XABPZM9DQvp8PSy2aS"],
                ]
            ],
            [
                "fffcf9f6f3f0edeae7e4e1dedbd8d5d2cfccc9c6c3c0bdbab7b4b1aeaba8a5a29f9c999693908d8a8784817e7b7875726f6c696663605d5a5754514e4b484542",
                [
                    ["m", "vAV2RP3TkTdrDTkEpLcQFJ7VCUeAEhFdU4GDWUEpb8etS81Vycbvoi3TPZRUWEVfCzpQLEncW7jndYhyhN1jogUm2LzH1m587467vZxxfsQAsCL", "vAUY4x9oHDSWm2aFjukGVxDHSqNzqnbhhmuGGWV2Z5QoxsPhsKYkEhtS7z5G7wvwJcWNzNGw8kwxVS9K22MbszM2TLZ11Pn87VQAqnVgKoUM5hC"],
                    ["m/0", "vAV2RSKD2BKohUaKLcChP5VNGH3gbeztB2kW4dzBkwgLWXsTfb3uNyPXYPzj5jmTr4fEju2SQ89X4i873seZMxyoxa9g1wVBVYFs3ysX38j6z21", "vAUY51RYYw8UF3QLGBLZdjbAWdnXCkLxQkPYpgEPitSG3HFfZHzioyEWGpeWhQtq6hWpCgm6zywhtWzHBBnHm93SnwDHHSWo1qYYyGcLkyKS7Vk"],
                    ["m/0/2147483647h", "vAV2RTUGGnML5NkRWUQsoXV1jcjEzQDniWvC9o4igLb7AGdr7tHMzroqkTnKh6FSaKPie8MLB9MA7idDV7PL6LawXsbESfiXG3z7qmD3oVCtPWA", "vAUY52aboY9zcwaSS3Yk4BaoyyU5bVZrxEZEuqJveHM2h2241bEBRrepUtS7Jo8wrS7uzCgeepoKBjQsqredY3XZX5fupX8rNZoZqeswbjUJdya"],
                    ["m/0/2147483647h/1", "vAV2RWHEgoLGF23cc661sBdahZfUKw6HphqTUEZaXQFSU9zHni9XJNLYeNAhXtT4c2bQx5i2vSRYXGJRopAV9E7KYMQXaSFL79xWKZdnHFPsd2C", "vAUY55PaDZ8vnasdXfDt7qjNwvQJw2SN4RUWEGonVM1MzuNVgR6LjNBXNnpV9bL5eJpCaP9CVTtYprihveueSwxWnR8pQoLhb7EmmRYtrE5FvcZ"],
                    ["m/0/2147483647h/1/2147483646h", "vAV2RXTGbmGcrR1Ku3KcbfT855MfEfZesgTxVwHU47wrJvFYF4UTQ3GZAtXoAbBTESyhVezjEGCXudt1cwFrfB1pEC5hQNneFMz8f9eJLwPpucK", "vAUY56Zc8X5HPyqLpcTUrKYvKS6Vqkuj7Q71FyXg24hmqfdk8mRGq37XuKBanFTaqgLeXpnqHxxFsU3ZaJ538q52VmqGghfC9QLBdedUP7KxKnL"],
                    ["m/0/2147483647h/1/2147483646h/2", "vAV2RYpJZCV8NbKZeJWWKjap3pjddj6m81P3A6uMTuJLwi78KFp2ZgCKMTUoEzrTPU4mXxrTX1qMMjihfV9NPVP3HApRDEJ9Jn7rMWyrRXdmi2K", "vAUY57ve5xHnvA9aZseNaPgcJBUUEpSqMj25v99ZRr4GUTVLCxkqzg3J5t8areXryFhM3t14ZtTfmB4Z4j8Xxvkvp2grKsVH5mcvJwpf3ndiogT"]
                ]
            ]
        ]

        for vector in vectors:
            seed = bytes.fromhex(vector[0])
            xprv = ExtendedPrivateKey.from_seed(seed)
            for seed_vector in vector[1]:
                path = seed_vector[0]
                derivedxprv = xprv.derive_path(path)
                self.assertEqual(derivedxprv.to_string(mainnet=True), seed_vector[1])
                self.assertEqual(derivedxprv.pubkey().to_string(mainnet=True), seed_vector[2])
