#!/usr/bin/env bash
# scripts/qilvano.sh makes a wallet only when there is none, and shows the error of one that does not open.
# One private regtest node, no Internet. Usage: tests/wallet_open.sh [folder of the programs]
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"; export QILVANO_BIN="${1:-$HOME/qilvano/build/bin}" NETWORK=regtest
W="$(mktemp -d)"; P=
trap '[ -z "$P" ] || kill "$P" 2>/dev/null || true; wait 2>/dev/null || true; rm -rf "$W"' EXIT
q() { HOME="$W" bash "$R/scripts/qilvano.sh" "$@"; }
fails() { if OUT="$(q address 2>&1)"; then echo "FAIL: $1 was accepted: $OUT"; exit 1; fi; grep -qi error <<< "$OUT" || { echo "FAIL: no error shown for $1"; exit 1; }; echo "PASS: $1 shows its error"; }
fails "a closed node"
mkdir -p "$W/.qilvano/regtest/wallets"
HOME="$W" "$QILVANO_BIN/qilvanod" -regtest -listen=0 -printtoconsole=0 & P=$!
for _ in $(seq 60); do q cli getblockcount >/dev/null 2>&1 && break; sleep 1; done
A="$(q address)"; F="$W/.qilvano/regtest/wallets/main/wallet.dat"; [ -f "$F" ]; echo "PASS: missing wallet is made"
q cli unloadwallet main >/dev/null
q address >/dev/null; q cli getaddressinfo "$A" | grep -q '"ismine": true'; echo "PASS: closed wallet is opened again, not replaced"
q cli unloadwallet main >/dev/null; cp "$F" "$W/copy"
printf 'SQLite format 3\0damaged' | dd of="$F" conv=notrunc status=none; S="$(sha256sum < "$F")"
fails "a damaged wallet"; [ "$S" = "$(sha256sum < "$F")" ]; echo "PASS: its file is untouched"
head -c 4096 /dev/zero > "$F"; S="$(sha256sum < "$F")"
fails "an unreadable wallet"; [ "$S" = "$(sha256sum < "$F")" ]; echo "PASS: its file is untouched"
cp "$W/copy" "$F"; q address >/dev/null; q cli getaddressinfo "$A" | grep -q '"ismine": true'; echo "PASS: the copy opens"
