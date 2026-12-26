// Copyright (c) 2013-present The Bitcoin Core developers
// Distributed under the MIT software license, see the accompanying
// file COPYING or http://www.opensource.org/licenses/mit-license.php.

#include <boost/test/unit_test.hpp>

#include <clientversion.h>
#include <key.h>
#include <key_io.h>
#include <streams.h>
#include <test/util/setup_common.h>
#include <util/bip32.h>
#include <util/strencodings.h>

#include <string>
#include <vector>

namespace {

struct TestDerivation {
    std::string pub;
    std::string prv;
    unsigned int nChild;
};

struct TestVector {
    std::string strHexMaster;
    std::vector<TestDerivation> vDerive;

    explicit TestVector(std::string strHexMasterIn) : strHexMaster(strHexMasterIn) {}

    TestVector& operator()(std::string pub, std::string prv, unsigned int nChild) {
        vDerive.emplace_back();
        TestDerivation &der = vDerive.back();
        der.pub = pub;
        der.prv = prv;
        der.nChild = nChild;
        return *this;
    }
};

TestVector test1 =
  TestVector("000102030405060708090a0b0c0d0e0f")
    ("vAUY4x9oHDSWm2aFkJEwPo8zzdfEbbTH29eSavhJG8fyzVGqaLXZ4Z7Vh5ufmqqxbN9R5p39E6Ho6Me4JEdNkoRsKRZ49TafGzuWXQpa3pBaKwn",
     "vAV2RP3TkTdrDTkEpj75993CkGvPzW7CnS1PptT6JBv4TjtdgdajdZGWxfFtAAic2VGK6C3BkqHLMSfnbqHdmG64QyfWZLzsxiBPMKLjJvS7MtE",
     BIP32_HARDENED_FLAG)
    ("vAUY4zRDGvjyrHhEtuNebZ1dsfmLvR1dQE8TGY8CEE46xgU7wcpjUneapEG5Z7QfLg3x62Ki6KqDpzi9GdbWhqAFPK1nM6NvCJoj3Lx8MRWndP2",
     "vAV2RRJskAwKJisDyLEnLtuqdK2WKKfZAWVQWVszGHJBRw5v3usv3noc5ocHwS4wSCeGoEvt88cCjoWfKbKMQrNFD3k2dDg2CftH4KyajyeZGyh",
     1)
    ("vAUY52bLUiHsEzaJjMR6KouWUQezynzjQFrkCro2pVpuuKGLBAKsCb4tmoAJyBsEkcmJ3jwkskHKwbCcrwLLBAL94xqieJDmfwozg5UueShV9cx",
     "vAV2RTUzwxVChRkHonHE59oiE3vANhefAYDhSpYprZ4zNZt8HTP3mbDv3NWXMVG138RKFKgZvxCdpWU5TXqaYCADzDEU8zdkGRf8j8HxGxF6DSV",
     BIP32_HARDENED_FLAG | 2)
    ("vAUY55CcXF7iwsRibXDBaQJsqQh9CwsFfoSjYQ2i4q855Bdmb1Wz1LuKgEiEXD45CVCcQG3VV8FwKXmbKGUctFsg8QzZECBuktsgPmQ3jbV7Qbh",
     "vAV2RW6GzVK4QJbhfx5KKkD5b3xJbrXBS5ognMnW6tN9YSFZhJaAaM4Lwp4SuXUd1MvoknhxXR9ZEvHygjaL8D5R7Jg8VcCJRMu5LQ3AuYfYKLh",
     2)
    ("vAUY57S1MgEg8M6hfzguGfWxiurTHm9zJPkvysv1KneYPdCNx79M57bgspBACY3TcHMLsaAfd8jtNGfhsgpcyZJsr1Tp8yk6b5mWQTJttFrLLSA",
     "vAV2RYKfpvS1anGgkRZ321RAUZ7cgfov4g7tDqfoMqtcrspB4QCXe7ki9PXNaqt5U2LEpaqf9LP89jk99vUnKdcmJhGAtrHPySinVNWLQzniPUP",
     1000000000)
    ("vAUY599mqMqvFUUuCLUMPD5h2crT5zjJ7tZxn8JZa52gbhasfEYjbXrM8vLDqMxQTYS4MGTD8UfguUNJU7De5QoihGcw1XABPZM9DQvp8PSy2aS",
     "vAV2Ra3SJc3FhuetGmLV8YytnG7cUuPDtAvv264Mc8Gm4xCfmXbvAY1NQVgSDhfHNwTKRzEuvhN4znHGA6V9rhdVReuiEM3d6MUVmi4hACSnqXR",
     0);

TestVector test2 =
  TestVector("fffcf9f6f3f0edeae7e4e1dedbd8d5d2cfccc9c6c3c0bdbab7b4b1aeaba8a5a29f9c999693908d8a8784817e7b7875726f6c696663605d5a5754514e4b484542")
    ("vAUY4x9oHDSWm2aFjukGVxDHSqNzqnbhhmuGGWV2Z5QoxsPhsKYkEhtS7z5G7wvwJcWNzNGw8kwxVS9K22MbszM2TLZ11Pn87VQAqnVgKoUM5hC",
     "vAV2RP3TkTdrDTkEpLcQFJ7VCUeAEhFdU4GDWUEpb8etS81Vycbvoi3TPZRUWEVfCzpQLEncW7jndYhyhN1jogUm2LzH1m587467vZxxfsQAsCL",
     0)
    ("vAUY51RYYw8UF3QLGBLZdjbAWdnXCkLxQkPYpgEPitSG3HFfZHzioyEWGpeWhQtq6hWpCgm6zywhtWzHBBnHm93SnwDHHSWo1qYYyGcLkyKS7Vk",
     "vAV2RSKD2BKohUaKLcChP5VNGH3gbeztB2kW4dzBkwgLWXsTfb3uNyPXYPzj5jmTr4fEju2SQ89X4i873seZMxyoxa9g1wVBVYFs3ysX38j6z21",
     0xFFFFFFFF)
    ("vAUY52aboY9zcwaSS3Yk4BaoyyU5bVZrxEZEuqJveHM2h2241bEBRrepUtS7Jo8wrS7uzCgeepoKBjQsqredY3XZX5fupX8rNZoZqeswbjUJdya",
     "vAV2RTUGGnML5NkRWUQsoXV1jcjEzQDniWvC9o4igLb7AGdr7tHMzroqkTnKh6FSaKPie8MLB9MA7idDV7PL6LawXsbESfiXG3z7qmD3oVCtPWA",
     1)
    ("vAUY55PaDZ8vnasdXfDt7qjNwvQJw2SN4RUWEGonVM1MzuNVgR6LjNBXNnpV9bL5eJpCaP9CVTtYprihveueSwxWnR8pQoLhb7EmmRYtrE5FvcZ",
     "vAV2RWHEgoLGF23cc661sBdahZfUKw6HphqTUEZaXQFSU9zHni9XJNLYeNAhXtT4c2bQx5i2vSRYXGJRopAV9E7KYMQXaSFL79xWKZdnHFPsd2C",
     0xFFFFFFFE)
    ("vAUY56Zc8X5HPyqLpcTUrKYvKS6Vqkuj7Q71FyXg24hmqfdk8mRGq37XuKBanFTaqgLeXpnqHxxFsU3ZaJ538q52VmqGghfC9QLBdedUP7KxKnL",
     "vAV2RXTGbmGcrR1Ku3KcbfT855MfEfZesgTxVwHU47wrJvFYF4UTQ3GZAtXoAbBTESyhVezjEGCXudt1cwFrfB1pEC5hQNneFMz8f9eJLwPpucK",
     2)
    ("vAUY57ve5xHnvA9aZseNaPgcJBUUEpSqMj25v99ZRr4GUTVLCxkqzg3J5t8areXryFhM3t14ZtTfmB4Z4j8Xxvkvp2grKsVH5mcvJwpf3ndiogT",
     "vAV2RYpJZCV8NbKZeJWWKjap3pjddj6m81P3A6uMTuJLwi78KFp2ZgCKMTUoEzrTPU4mXxrTX1qMMjihfV9NPVP3HApRDEJ9Jn7rMWyrRXdmi2K",
     0);

TestVector test3 =
  TestVector("4b381541583be4423346c643850da4b320e46a87ae3d2a4e6da11eba819cd4acba45d239319ac14f863b8d5ab5a0d0c64d2e8a1e7d1457df2e5a3c51c73235be")
    ("vAUY4x9oHDSWm2aFiyCS2Li5epe2iRvoTe4XyrFaxNSNEZUVqZn1tr8Q5FJnbwTv8D62AT2nxkpxt6yATKzWihPTsgD98dgLr3r1dW1NrDCDFZv",
     "vAV2RP3TkTdrDTkEoQ4ZmgcHQTuC7LajDvRVDp1NzRgShp6HwrqCTrHRLpezzEDqA23jQwTN53RtXySh41d437dBopVXY3dmJVS6DHdKKhpVQD8",
      BIP32_HARDENED_FLAG)
    ("vAUY4zX12BGeSPwbvWHqFV3ai5PhQnYBcVUSPLVXmc8DAsPs6auUULuG9i6VufJRrZgmMpXdjiahj4Af5nvrewKeSvV5ojdEPuLp7gNHWcw4nkF",
     "vAV2RRQfVRTytq7azw9xzpwnTierohC7NmqPdJFKofNHe81fCsxf3M4HRHSiHzaBVyNes66n5zDmBi59hZGCcLCwZah9yBYp3ehuLJayH9Dm81b",
      0);

TestVector test4 =
  TestVector("3ddd5602285899a946114506157c7997e5444528f3003f6134712147db19b678")
    ("vAUY4x9oHDSWm2aFm2hzs54tTa6vLfWyNtUHDywzL77x76KBgTbM6kjAHTrtJ4ib9eg5jzAM7S49psjuGCme8uQNxY53u3yRQMopY6gbw3yAPEs",
     "vAV2RP3TkTdrDTkEqTa8cQy6DDN5jaAu9AqETwhnNAN2aLvynkeXfktBZ3D6gPVxAkSuzQQzBEK2UJeTh2FLhCt6te9v3HVoMNKkVRVU5suhYmF",
     BIP32_HARDENED_FLAG)
    ("vAUY51JufbZB8nghPuj8VPzfTyCgnbQF6BzpyHZeg5HvkYPAAzeTf69tRWYETezMBH3DA5vi4USmRog9o8Thqgrn3r85wNQPHAuCauEejV4wpBc",
     "vAV2RSCa8qkWbDrgULbGEjtsDcTrBW4ArUMnDFKSi8Y1DnzxHHheE6Juh5tSqwRCDZdGxPSRhoVFnkkYdgSSJaYjuH2qtfoUZHmkUgXGpq4fNaq",
     BIP32_HARDENED_FLAG | 1)
    ("vAUY53SbKaxBeWjJ54amdfuZZqnXxXaKb7hddDcUSpp8QjUbx5xyXadbedW7Mbkt2TftjsY4xFNstG28mcncJHfvm94THAFSEuP9TKbYo4GSysV",
     "vAV2RULFnq9X6wuH9VSuP1omKV3hMSEFMQ4asBNGUt4Csz6Q4P2A6ancvCrKjuPHGxf739qXtQKDZPrRLeG9hWVsBfW591WVfL25LN4xvQWt9j9",
     0);

const std::vector<std::string> TEST5 = {
    "vAUY4x9oHDSWm2aFix9Ptpno8y7ddWqhnYSqBCGxpEiwWRiFTEG5oumuJEmTK9tYLEVApDsDpoFeHGyaRxwg3mnRtb5pF8exzfdwedreUz7TJzp",
    "vAV2RP3TkTdrDTkEoP1XeAgztcNo2RVdYponRA2krHy1ygL3ZXKGNuvvZp7fhgg5WKzAtz1FTReqzDp4SX3Uz2dmZtvPMWUymPgQ87dD26bTQbb",
    "vAUY4x9oHDSWm2aFix9Ptpno8y7ddWqhnYSqBCGxpEiwWRiFTEG5oumuJEmTKHfX3AHJDva8N5aTubTaFFLmiEFJVQTKPgwPyGPXdFtCTWNL2k6",
    "vAV2RP3TkTdrDTkEoP1XeAgztcNo2RVdYponRA2krHy1ygL3ZXKGNuvvZp7fhh3Btzffk727VKUE9E69jveP8GFbT8yh5GmTyBMxHR7rztdEruj",
    "vAUY4x9oHDSWm2aFix9Ptpno8y7ddWqhnYSqBCGxpEiwWRiFTEG5oumuJEmTKBqHWTwCfeYSxcqMBrbaPHYSxtQ9YHvh2mj5EpKqeHs2yeVKfH2",
    "vAV2RP3TkTdrDTkEoP1XeAgztcNo2RVdYponRA2krHy1ygL3ZXKGNuvvZp7fhbCxNJKaBpzS5rj7RVE9sxr4NvQSW2T4iMZ9EjJGJT6hWvsaKP6",
    "vAV2RP3taC7wcZCXsb7TJRx453o2arN8J7XvuS5qYg1K79x1krSgWEFb2GEj87n2HvCaxzHjFiRQq1AmuchxFcKFw8W7NjE22gVdDZn2np2vueE",
    "vAUY4xAE6wvcA82YoAFKZ63rKQXsBwiCXqAyfUL3WcmEduLDeZPVwE6ZkgtWjqpDkLvr1PXnds364gk6vpCYMoA1gyHw7wPtoabENj5GFAuQEYZ",
    "vAV2RP3TkTdrHFmPf2znnREWAQ4QTH7C5gELorhGcj5qV2Nwkg8Ni98B9W9uRkGWyLY1rJVo2SkXXYN65KWpDV7Tgw5Qia4Z6Vg3LcLUV3YHV6j",
    "vAUY4x9oHDSWppbQac8f35LJQkoF4NTGKPsPZtwUafqm1mm9eP5C98y9svoh3UJiRmGGthjrQbNCmDwR6X1QKfxDSmsETnERsPmeVmdhwM72ruc",
    "DMwo58pR1QLEFihHiXPVykYB6fJmsTeHvyTp7hRThAtCX8CvYzgPcn8XnmdfHGMQzT7ayAmfo4z3gY5KfbrZWZ6St24UVf2Qgo6oujFktLHdHY4",
    "DMwo58pR1QLEFihHiXPVykYB6fJmsTeHvyTp7hRThAtCX8CvYzgPcn8XnmdfHPmHJiEDXkTiJTVV9rHEBUem2mwVbbNfvT2MTcAqj3nesx8uBf9",
    "vAV2RP3TkTdrDTkEoP1XeAgztcNo2RVdYponRA2krHy1ygL3ZXKGNuvvZp7fhZGDC4sYLQKCx39QWuc9veFHTonirKcBviV2zacNJo6JzzLcXqo",
    "vAV2RP3TkTdrDTkEoP1XeAgztcNo2RVdYponRA2krHy1ygL3ZXKGNuvvZp7fhbCxNJKaBpzS5rj7RVE9sxqyr43Xy1CHFeJ9ysawcA5KjCcHJ36",
    "vAUY4x9oHDSWm2aFix9Ptpno8y7ddWqhnYSqBCGxpEiwWRiFTEG5oumuJEmTKDn2ghPEX5Dg6SR46SDaLc9Dt11sBzmZpQoBUy1jdwsRTg9GeQw",
    "xprv9s21ZrQH143K3QTDL4LXw2F7HEK3wJUD2nW2nRk4stbPy6cq3jPPqjiChkVvvNKmPGJxWUtg6LnF5kejMRNNU3TGtRBeJgk33yuGBxrMPHL"
};

void RunTest(const TestVector& test)
{
    std::vector<std::byte> seed{ParseHex<std::byte>(test.strHexMaster)};
    CExtKey key;
    CExtPubKey pubkey;
    key.SetSeed(seed);
    pubkey = key.Neuter();
    for (const TestDerivation &derive : test.vDerive) {
        unsigned char data[74];
        key.Encode(data);
        pubkey.Encode(data);

        // Test private key
        BOOST_CHECK(EncodeExtKey(key) == derive.prv);
        BOOST_CHECK(DecodeExtKey(derive.prv) == key); //ensure a base58 decoded key also matches

        // Test public key
        BOOST_CHECK(EncodeExtPubKey(pubkey) == derive.pub);
        BOOST_CHECK(DecodeExtPubKey(derive.pub) == pubkey); //ensure a base58 decoded pubkey also matches

        // Derive new keys
        CExtKey keyNew;
        BOOST_CHECK(key.Derive(keyNew, derive.nChild));
        CExtPubKey pubkeyNew = keyNew.Neuter();
        if (!(derive.nChild & BIP32_HARDENED_FLAG)) {
            // Compare with public derivation
            CExtPubKey pubkeyNew2;
            BOOST_CHECK(pubkey.Derive(pubkeyNew2, derive.nChild));
            BOOST_CHECK(pubkeyNew == pubkeyNew2);
        }
        key = keyNew;
        pubkey = pubkeyNew;
    }
}

}  // namespace

BOOST_FIXTURE_TEST_SUITE(bip32_tests, BasicTestingSetup)

BOOST_AUTO_TEST_CASE(bip32_test1) {
    RunTest(test1);
}

BOOST_AUTO_TEST_CASE(bip32_test2) {
    RunTest(test2);
}

BOOST_AUTO_TEST_CASE(bip32_test3) {
    RunTest(test3);
}

BOOST_AUTO_TEST_CASE(bip32_test4) {
    RunTest(test4);
}

BOOST_AUTO_TEST_CASE(bip32_test5) {
    for (const auto& str : TEST5) {
        auto dec_extkey = DecodeExtKey(str);
        auto dec_extpubkey = DecodeExtPubKey(str);
        BOOST_CHECK_MESSAGE(!dec_extkey.key.IsValid(), "Decoding '" + str + "' as xprv should fail");
        BOOST_CHECK_MESSAGE(!dec_extpubkey.pubkey.IsValid(), "Decoding '" + str + "' as xpub should fail");
    }
}

BOOST_AUTO_TEST_CASE(bip32_derive_ext_key)
{
    const CExtKey master{DecodeExtKey(test1.vDerive[0].prv)};
    const std::vector<uint32_t> path{test1.vDerive[0].nChild, test1.vDerive[1].nChild};
    const auto derived{DeriveExtKey(master, path)};
    BOOST_REQUIRE(derived);
    BOOST_CHECK(EncodeExtKey(derived->first) == test1.vDerive[2].prv);

    KeyOriginInfo expected_origin;
    expected_origin.fingerprint = master.id_key_fingerprint();
    expected_origin.path = path;
    BOOST_CHECK(derived->second == expected_origin);

    const auto root{DeriveExtKey(master, {})};
    BOOST_REQUIRE(root);
    BOOST_CHECK(root->first == master);
    expected_origin.path.clear();
    BOOST_CHECK(root->second == expected_origin);

    CExtKey max_depth{master};
    for (auto i{0}; i++ < 255;) {
        CExtKey next_key;
        BOOST_REQUIRE(max_depth.Derive(next_key, 0));
        max_depth = next_key;
    }
    BOOST_CHECK(!DeriveExtKey(max_depth, {0}));
}

BOOST_AUTO_TEST_CASE(bip32_has_hardened_derivation)
{
    const std::vector<uint32_t> empty;
    const std::vector<uint32_t> unhardened{0, 1, 2};
    const std::vector<uint32_t> hardened{BIP32_HARDENED_FLAG};
    const std::vector<uint32_t> mixed{0, BIP32_HARDENED_FLAG | 1, 2};
    BOOST_CHECK(!HasHardenedDerivation(empty));
    BOOST_CHECK(!HasHardenedDerivation(unhardened));
    BOOST_CHECK(HasHardenedDerivation(hardened));
    BOOST_CHECK(HasHardenedDerivation(mixed));
}

BOOST_AUTO_TEST_CASE(bip32_max_depth) {
    CExtKey key_parent{DecodeExtKey(test1.vDerive[0].prv)}, key_child;
    CExtPubKey pubkey_parent{DecodeExtPubKey(test1.vDerive[0].pub)}, pubkey_child;

    // We can derive up to the 255th depth..
    for (auto i = 0; i++ < 255;) {
        BOOST_CHECK(key_parent.Derive(key_child, 0));
        std::swap(key_parent, key_child);
        BOOST_CHECK(pubkey_parent.Derive(pubkey_child, 0));
        std::swap(pubkey_parent, pubkey_child);
    }

    // But trying to derive a non-existent 256th depth will fail!
    BOOST_CHECK(key_parent.nDepth == 255);
    BOOST_CHECK(pubkey_parent.nDepth == 255);
    BOOST_CHECK(!key_parent.Derive(key_child, 0));
    BOOST_CHECK(!pubkey_parent.Derive(pubkey_child, 0));
}

BOOST_AUTO_TEST_CASE(parse_hd_keypath)
{
    std::vector<uint32_t> keypath;

    BOOST_CHECK(ParseHDKeypath("1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1", keypath));
    BOOST_CHECK(!ParseHDKeypath("///////////////////////////", keypath));

    BOOST_CHECK(ParseHDKeypath("1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1'/1", keypath));
    BOOST_CHECK(!ParseHDKeypath("//////////////////////////'/", keypath));

    BOOST_CHECK(ParseHDKeypath("1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/", keypath));
    BOOST_CHECK(!ParseHDKeypath("1///////////////////////////", keypath));

    BOOST_CHECK(ParseHDKeypath("1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1/1'/", keypath));
    BOOST_CHECK(!ParseHDKeypath("1/'//////////////////////////", keypath));

    BOOST_CHECK(ParseHDKeypath("", keypath));
    BOOST_CHECK(!ParseHDKeypath(" ", keypath));

    BOOST_CHECK(ParseHDKeypath("0", keypath));
    BOOST_CHECK(!ParseHDKeypath("O", keypath));

    BOOST_CHECK(ParseHDKeypath("0000'/0000'/0000'", keypath));
    BOOST_CHECK(!ParseHDKeypath("0000,/0000,/0000,", keypath));

    BOOST_CHECK(ParseHDKeypath("01234", keypath));
    BOOST_CHECK(!ParseHDKeypath("0x1234", keypath));

    BOOST_CHECK(ParseHDKeypath("1", keypath));
    BOOST_CHECK(!ParseHDKeypath(" 1", keypath));

    BOOST_CHECK(ParseHDKeypath("42", keypath));
    BOOST_CHECK(!ParseHDKeypath("m42", keypath));

    // A path element's numeric part is capped at 2^31-1; the top bit is
    // reserved for the hardened marker (h or ').
    BOOST_CHECK(ParseHDKeypath("2147483647", keypath));  // 0x7fffffff, largest normal index
    BOOST_CHECK(!ParseHDKeypath("2147483648", keypath)); // 0x80000000, would set the hardened bit
    BOOST_CHECK(!ParseHDKeypath("4294967295", keypath)); // 0xffffffff
    BOOST_CHECK(!ParseHDKeypath("4294967296", keypath)); // uint32_t max + 1

    BOOST_CHECK(ParseHDKeypath("m", keypath));
    BOOST_CHECK(!ParseHDKeypath("n", keypath));

    BOOST_CHECK(ParseHDKeypath("m/", keypath));
    BOOST_CHECK(!ParseHDKeypath("n/", keypath));

    BOOST_CHECK(ParseHDKeypath("m/0", keypath));
    BOOST_CHECK(!ParseHDKeypath("n/0", keypath));

    BOOST_CHECK(ParseHDKeypath("m/0'", keypath));
    BOOST_CHECK(!ParseHDKeypath("m/0''", keypath));

    BOOST_CHECK(ParseHDKeypath("m/0h", keypath));
    BOOST_CHECK(!ParseHDKeypath("m/0hh", keypath));
    BOOST_CHECK(!ParseHDKeypath("m/0x", keypath));
    BOOST_CHECK(!ParseHDKeypath("m/0a", keypath));
    BOOST_CHECK(!ParseHDKeypath("m/0G", keypath));
    BOOST_CHECK(!ParseHDKeypath("m/h0", keypath));

    keypath.clear();
    BOOST_REQUIRE(ParseHDKeypath("m/0h/1h/2h", keypath));
    BOOST_REQUIRE_EQUAL(keypath.size(), 3);
    BOOST_CHECK_EQUAL(keypath[0], BIP32_HARDENED_FLAG);
    BOOST_CHECK_EQUAL(keypath[1], BIP32_HARDENED_FLAG | 1);
    BOOST_CHECK_EQUAL(keypath[2], BIP32_HARDENED_FLAG | 2);

    BOOST_CHECK(ParseHDKeypath("m/0'/0'", keypath));
    BOOST_CHECK(ParseHDKeypath("m/0h/0h", keypath));
    BOOST_CHECK(ParseHDKeypath("m/0'/0h", keypath));
    BOOST_CHECK(!ParseHDKeypath("m/'0/0'", keypath));
    BOOST_CHECK(!ParseHDKeypath("m/h0/0'", keypath));

    BOOST_CHECK(ParseHDKeypath("m/0/0", keypath));
    BOOST_CHECK(!ParseHDKeypath("n/0/0", keypath));

    BOOST_CHECK(ParseHDKeypath("m/0/0/00", keypath));
    BOOST_CHECK(!ParseHDKeypath("m/0/0/f00", keypath));

    BOOST_CHECK(ParseHDKeypath("m/0/0/000000000000000000000000000000000000000000000000000000000000000000000000000000000000", keypath));
    BOOST_CHECK(!ParseHDKeypath("m/1/1/111111111111111111111111111111111111111111111111111111111111111111111111111111111111", keypath));

    BOOST_CHECK(ParseHDKeypath("m/0/00/0", keypath));
    BOOST_CHECK(!ParseHDKeypath("m/0'/00/'0", keypath));

    BOOST_CHECK(ParseHDKeypath("m/1/", keypath));
    BOOST_CHECK(!ParseHDKeypath("m/1//", keypath));

    // The cap applies to every element, wherever it sits in the path.
    BOOST_CHECK(ParseHDKeypath("m/2147483647", keypath));
    BOOST_CHECK(!ParseHDKeypath("m/2147483648", keypath));
    BOOST_CHECK(!ParseHDKeypath("m/4294967295", keypath));
    BOOST_CHECK(!ParseHDKeypath("m/4294967296", keypath));

    BOOST_CHECK(ParseHDKeypath("m/0/2147483647", keypath));
    BOOST_CHECK(!ParseHDKeypath("m/0/2147483648", keypath));
    BOOST_CHECK(!ParseHDKeypath("m/0/4294967295", keypath));
    BOOST_CHECK(!ParseHDKeypath("m/0/4294967296", keypath));
}

BOOST_AUTO_TEST_SUITE_END()
