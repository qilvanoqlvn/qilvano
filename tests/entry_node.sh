#!/usr/bin/env bash
# A wallet, a public entry point beside it, and a newcomer that knows only the entry point, linked through the real Tor network.
# Private regtest. Needs Tor and Internet access, so it is not part of the other tests. Usage: tests/entry_node.sh [folder of the programs]
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"; export QILVANO_BIN="${1:-$HOME/qilvano/build/bin}" NETWORK=regtest
W="$(mktemp -d)"; mkdir -p "$W/a" "$W/n"; PIDS=()
trap 'kill "${PIDS[@]}" 2>/dev/null || true; wait 2>/dev/null || true; rm -rf "$W"' EXIT
a() { HOME="$W/a" bash "$R/scripts/qilvano.sh" "$@"; }
n() { "$QILVANO_BIN/qilvano-cli" -datadir="$W/n" -regtest -rpcport=37452 "$@"; }
until_ok() { local n=$1; shift; for _ in $(seq "$n"); do if "$@" >/dev/null 2>&1; then return 0; fi; sleep 1; done; echo "FAIL: $*"; tail -5 "$W"/a/.qilvano*/tor/regtest.log 2>/dev/null || true; exit 1; }
onion() { "$@" tor | grep -oE '[a-z2-7]{56}\.onion'; }
start() { HOME="$W/a" bash "$R/scripts/qilvano.sh" "$@" -printtoconsole=0 & PIDS+=($!); }
local_only() { if ss -Htunap | grep "pid=$1," | awk '{print $5, $6}' | grep -vE '^127\.0\.0\.1:[0-9]+ (127\.0\.0\.1:[0-9]+|0\.0\.0\.0:\*)$|^\[::1\]:[0-9]+ (\[::1\]:[0-9]+|\[::\]:\*)$'; then echo "FAIL: socket outside this computer"; exit 1; fi; }

# "join" saves the entry points and turns Tor mode on, and refuses a list without any address.
printf '# note\n%056d.onion\n' 0 | tr 0 a > "$W/points"; for _ in 1 2; do HOME="$W/j" ENTRY_POINTS="$W/points" bash "$R/scripts/qilvano.sh" join >/dev/null; done
[ "$(wc -l < "$W/j/.qilvano/tor/links")" = 1 ]; [ -e "$W/j/.qilvano/tor/on" ]; echo "# empty" > "$W/points"
if HOME="$W/j" ENTRY_POINTS="$W/points" bash "$R/scripts/qilvano.sh" join >/dev/null; then echo "FAIL: join without an entry point"; exit 1; fi; echo "PASS: join"

a tor on >/dev/null; start node; start entry node
until_ok 60 a cli getblockcount; until_ok 60 a entry cli getblockcount; until_ok 60 onion a; until_ok 60 onion a entry
# A new Tor can need a minute to start. A link asked for before that is only tried again once a minute.
tor_ready() { grep -q "Bootstrapped 100%" "$W/a/$1/tor/regtest.log"; }
until_ok 180 tor_ready .qilvano; until_ok 60 tor_ready .qilvano-entry
A="$(onion a)"; O="$(onion a entry)"; [ "$A" != "$O" ]; echo "PASS: both run together, each with its own Tor address"
a cli createwallet main >/dev/null; a cli generatetoaddress 101 "$(a address)" >/dev/null; a entry connect "$A" >/dev/null
height() { local h=$1; shift; [ "$("$@" getblockcount)" = "$h" ]; }
# The entry point needs the chain before it takes newcomers: see docs/NODE_SETUP.md.
until_ok 200 height 101 a entry cli
"$QILVANO_BIN/qilvanod" -datadir="$W/n" -regtest -rpcport=37452 -listen=0 -natpmp=0 -fallbackfee=0.0001 -proxy=127.0.0.1:37350 -onlynet=onion -addnode="$O" -printtoconsole=0 & PIDS+=($!)
until_ok 30 n getblockcount; until_ok 200 height 101 n; echo "PASS: a newcomer gets the chain from the entry point"
[ "$(n getpeerinfo | grep -c '"addr":.*onion')" = 1 ]; n createwallet main >/dev/null; T="$(n getnewaddress)"
X="$(a cli sendtoaddress "$T" 1.5)"; until_ok 90 n getmempoolentry "$X"; n generatetoaddress 1 "$T" >/dev/null; until_ok 60 height 102 a cli
[ "$(a cli getbestblockhash)" = "$(n getbestblockhash)" ]; n getreceivedbyaddress "$T" | grep -q '^1\.5'; echo "PASS: payment to the newcomer, block from the newcomer back to the wallet"
if a entry cli listwallets >/dev/null 2>&1; then echo "FAIL: the entry point can hold a wallet"; exit 1; fi
for c in wallet address balance mine; do if a entry $c >/dev/null 2>&1; then echo "FAIL: entry $c"; exit 1; fi; done; echo "PASS: no wallet in the entry point"
for p in "${PIDS[@]}"; do local_only "$p"; done; echo "PASS: no direct connection"
kill "${PIDS[1]}"; wait "${PIDS[1]}" || true; a cli getblockcount >/dev/null; start entry node
until_ok 60 onion a entry; [ "$(onion a entry)" = "$O" ]; until_ok 200 a entry cli getblockhash 102; echo "PASS: a restart keeps the address and leaves the wallet open"
