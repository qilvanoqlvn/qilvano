#!/usr/bin/env bash
# Links two private regtest nodes through the real Tor network, one of them started by scripts/qilvano.sh in Tor mode.
# Needs Tor and Internet access, so it is not part of the other tests. Usage: tests/tor_link.sh [folder of the programs]
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"; export QILVANO_BIN="${1:-$HOME/qilvano/build/bin}" NETWORK=regtest
W="$(mktemp -d)"; mkdir -p "$W/a" "$W/b"; PIDS=()
trap 'kill "${PIDS[@]}" 2>/dev/null || true; wait 2>/dev/null || true; rm -rf "$W"' EXIT
a() { HOME="$W/a" bash "$R/scripts/qilvano.sh" "$@"; }
b() { "$QILVANO_BIN/qilvano-cli" -datadir="$W/b" -regtest -rpcport=37442 "$@"; }
until_ok() { local n=$1; shift; for _ in $(seq "$n"); do if "$@" >/dev/null 2>&1; then return 0; fi; sleep 1; done; echo "FAIL: $*"; tail -5 "$W/a/.qilvano/tor/regtest.log" 2>/dev/null || true; exit 1; }
has_onion() { a tor | grep -q "Address of this computer"; }
linked() { [ "$(b getconnectioncount)" = 1 ]; }
same() { [ "$(b getblockcount)" = 101 ] && [ "$(b getbestblockhash)" = "$(a cli getbestblockhash)" ]; }

a tor on >/dev/null
HOME="$W/a" bash "$R/scripts/qilvano.sh" node -printtoconsole=0 & PIDS+=($!)
until_ok 60 a cli getblockcount; until_ok 60 has_onion
O="$(a tor | grep -oE '[a-z2-7]{56}\.onion')"; a cli createwallet main >/dev/null; a cli generatetoaddress 101 "$(a address)" >/dev/null
"$QILVANO_BIN/qilvanod" -datadir="$W/b" -regtest -rpcport=37442 -listen=0 -natpmp=0 -proxy=127.0.0.1:37350 -onlynet=onion -addnode="$O" -printtoconsole=0 & PIDS+=($!)
until_ok 30 b getblockcount
# A new Tor address can take a minute to be found.
until_ok 200 linked; until_ok 60 same; echo "PASS: linked through Tor, 101 blocks received"
b getpeerinfo | grep -q '"network": "onion"'
# Every socket of the first node stays on this computer.
if ss -Htunap | grep "pid=${PIDS[0]}," | awk '{print $5, $6}' | grep -vE '^(127\.0\.0\.1|\[::1\]):[0-9]+ (127\.0\.0\.1:[0-9]+|\[::1\]:[0-9]+|0\.0\.0\.0:\*|\[::\]:\*)$'; then echo "FAIL: socket outside this computer"; exit 1; fi
echo "PASS: no direct connection"
if a connect 192.0.2.1 >/dev/null; then echo "FAIL: direct address accepted"; exit 1; fi
if a node >/dev/null 2>&1; then echo "FAIL: second node started"; exit 1; fi
a cli getblockcount >/dev/null; pgrep -f "$W/a/.qilvano/tor/regtest.conf" >/dev/null; echo "PASS: a second start is refused and leaves the first alone"

# Restart at once: same Tor address, and Tor ends with the node.
kill "${PIDS[0]}"; wait "${PIDS[0]}" || true
HOME="$W/a" bash "$R/scripts/qilvano.sh" node -printtoconsole=0 & PIDS+=($!)
until_ok 60 a cli getblockcount; until_ok 60 has_onion; a tor | grep -q "$O"; echo "PASS: quick restart keeps the Tor address"
kill "${PIDS[2]}"; wait "${PIDS[2]}" || true
tor_ended() { ! pgrep -f "$W/a/.qilvano/tor/regtest.conf"; }
until_ok 60 tor_ended; echo "PASS: Tor ends with the node"

# Without the Tor program, nothing may start.
LIMIT="$(command -v timeout)"; mkdir "$W/bin"; for c in bash dirname uname id pgrep pkill sed grep ps; do ln -s "$(command -v $c)" "$W/bin/$c"; done
if PATH="$W/bin" HOME="$W/a" "$LIMIT" 10 "$W/bin/bash" "$R/scripts/qilvano.sh" node > "$W/out" 2>&1 || ! grep -q "Tor is not installed" "$W/out"; then echo "FAIL: started without Tor"; cat "$W/out"; exit 1; fi
echo "PASS: refuses to start without Tor"
