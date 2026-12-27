#!/usr/bin/env bash
# Everyday commands for a Qilvano node (WSL2 Ubuntu or macOS).
#   node      run the node in this window (Ctrl+C stops it cleanly)
#   address   print a new receiving address     balance   show balances
#   wallet    open Qilvano Wallet (it runs its own node: stop "node" first)
#   mine      mine with real proof of work       explorer  open on http://127.0.0.1:8088
#   connect IP[:PORT]   link to another computer until the next restart     peers   list linked nodes
#   tor on    link through Tor only, which hides the Internet address (tor off, tor: show the state)
#   join      enter the network through Tor
#   cli ...   any qilvano-cli command
#   entry node   run a public entry point beside the wallet: own folder, own Tor address, no coins in it.
#                "entry" also works before tor, connect, peers and cli
# NETWORK=regtest selects a private local network, NETWORK=testnet a test network (default: main, the real one).
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"; APPS="$HERE/apps"; N="${NETWORK:-main}"
# The Windows and Mac versions keep the programs beside the scripts.
if [ -x "$HERE/bin/qilvanod" ]; then B="$HERE/bin"; else B="$HOME/qilvano/build/bin"; fi; B="${QILVANO_BIN:-$B}"
if [ "$(uname)" = Darwin ]; then D="$HOME/Library/Application Support/Qilvano"; else D="$HOME/.qilvano"; fi
case "$N" in main|testnet|regtest) ;; *) echo "NETWORK must be main, testnet or regtest."; exit 2 ;; esac
# An entry point only passes blocks and payments on. It is always in Tor mode and never holds a wallet.
E=(); ENTRY=
if [ "${1:-}" = entry ]; then
  shift; ENTRY=1; D="$D-entry"
  case "${1:-}" in node|connect|peers|cli) ;; tor) [ $# -eq 1 ] || { echo "An entry point is always in Tor mode."; exit 2; } ;; *) echo "Usage: entry node|tor|connect|peers|cli"; exit 2 ;; esac
  mkdir -p "$D/tor"; chmod 700 "$D" "$D/tor"; touch "$D/tor/on"
  case "$N" in main) R=17336 ;; testnet) R=27336 ;; regtest) R=37336 ;; esac
  E=("-datadir=$D" "-rpcport=$R")
fi
# The folder S holds the data of the network: the main one is directly in D, as in Bitcoin Core.
if [ "$N" = main ]; then S="$D" F=-chain=main; else S="$D/$N" F="-$N"; fi
# The wallet is "main", or "principal" where an earlier version already made that one.
if [ -n "${WALLET:-}" ]; then W="$WALLET"; elif [ -d "$S/wallets/principal" ] || [ -d "$S/principal" ]; then W=principal; else W=main; fi
# natpmp=0: never ask the home router to open a port.
OPTS=(-txindex=1 -fallbackfee=0.0001 -dbcache=100 -natpmp=0)
if [ -n "$ENTRY" ]; then OPTS=(-disablewallet=1 -dbcache=50 -maxmempool=50 -maxconnections=60 -natpmp=0 -dnsseed=0); fi
cli() { "$B/qilvano-cli" ${E[@]+"${E[@]}"} "$F" "$@"; }
wallet() {
  local open known
  open="$(cli listwallets)"; if grep -qF "\"$W\"" <<< "$open"; then return 0; fi
  # A wallet is made only when there is none. One that exists but does not open shows its error.
  known="$(cli listwalletdir)"
  if grep -qF "\"name\": \"$W\"" <<< "$known"; then cli loadwallet "$W" >/dev/null; else cli createwallet "$W" >/dev/null; fi
}
# Tor mode: this folder holds "on", the saved links and a private Tor. Tor ends with the node or wallet that started it.
T="$D/tor"; LINKS="$T/links"
case "$N" in main) P=1735 L=17334 LINKS="$T/links-main" ;; testnet) P=2735 L=27334 ;; regtest) P=3735 L=37334 ;; esac
if [ -n "$ENTRY" ]; then P=$((P + 1)) L=$((L + 1)); fi
use_tor() {
  [ -e "$T/on" ] || return 0
  # Never fall back to a direct connection.
  command -v tor >/dev/null || { echo "Tor mode is on but Tor is not installed. Nothing was started."; exit 1; }
  local old; old="$(sed -n 's/^__OwningControllerProcess //p' "$T/$N.conf" 2>/dev/null || true)"
  if [ -n "$old" ] && ps -p "$old" -o command= 2>/dev/null | grep -qE 'qilvano(d|-qt)'; then echo "Qilvano is already open."; exit 1; fi
  # After a quick restart, the Tor of the previous run may still be closing.
  pkill -u "$(id -u)" -f "tor -f $T/$N.conf" || true
  for _ in $(seq 20); do pgrep -u "$(id -u)" -f "tor -f $T/$N.conf" >/dev/null || break; sleep 0.5; done
  mkdir -p "$T/$N"; chmod 700 "$T" "$T/$N"; rm -f "$T/$N/control_auth_cookie"
  printf 'DataDirectory "%s"\nSocksPort 127.0.0.1:%s\nControlPort 127.0.0.1:%s\nCookieAuthentication 1\n__OwningControllerProcess %s\n' "$T/$N" "${P}0" "${P}1" "$$" > "$T/$N.conf"
  tor -f "$T/$N.conf" --RunAsDaemon 1 --Log "notice file $T/$N.log" --quiet || { echo "Tor did not start (see $T/$N.log). Nothing was started."; exit 1; }
  OPTS+=("-proxy=127.0.0.1:${P}0" -onlynet=onion "-torcontrol=127.0.0.1:${P}1" -listen=1 -listenonion=1 "-bind=127.0.0.1:$L=onion" -discover=0)
  if [ -f "$LINKS" ]; then while read -r A; do OPTS+=("-addnode=$A"); done < "$LINKS"; fi
}
# A new data folder gets "wallets" inside. A folder with blocks but without it keeps its wallets where they are.
folder() { [ -n "$ENTRY" ] || [ -d "$S/blocks" ] || mkdir -p "$S/wallets"; }
CMD="${1:-}"; [ $# -eq 0 ] || shift
case "$CMD" in
  node) folder; use_tor; exec "$B/qilvanod" ${E[@]+"${E[@]}"} "$F" "${OPTS[@]}" -printtoconsole=1 ${1+"$@"} ;;
  wallet)
    folder
    if pgrep -u "$(id -u)" -f "qilvanod $F" >/dev/null; then echo "Stop the node window first (Ctrl+C), then try again."; exit 1; fi
    if [ -d "$S/wallets/$W" ] || { [ ! -d "$S/wallets" ] && [ -d "$S/$W" ]; }; then OPTS+=("-wallet=$W"); fi
    use_tor; exec "$B/qilvano-qt" "$F" "${OPTS[@]}" -server=1 ${1+"$@"} ;;
  address) wallet; cli -rpcwallet="$W" getnewaddress ;;
  balance) wallet; cli -rpcwallet="$W" getbalances ;;
  mine) wallet; exec python3 "$APPS/qilvano_miner.py" "$(cli -rpcwallet="$W" getnewaddress Mining)" --network "$N" ${1+"$@"} ;;
  explorer) exec python3 "$APPS/qilvano_explorer.py" --network "$N" ${1+"$@"} ;;
  connect)
    [ $# -eq 1 ] || { echo "Usage: connect ADDRESS"; exit 2; }
    if [[ "$1" =~ ^[a-z2-7]{56}\.onion(:[0-9]{1,5})?$ ]]; then
      [ -e "$T/on" ] || { echo "This is a Tor address. Use first: tor on"; exit 1; }
      # Tor links are kept for the next starts.
      grep -qxF "$1" "$LINKS" 2>/dev/null || echo "$1" >> "$LINKS"
    elif [ -e "$T/on" ]; then echo "Tor mode is on: give the .onion address of the other computer."; exit 1; fi
    cli addnode "$1" add; echo "Linking to $1. Through Tor this can take two minutes. Check with: peers" ;;
  join)
    [ "$N" = main ] || [ -n "${ENTRY_POINTS:-}" ] || { echo "Only the main network has entry points."; exit 1; }
    LIST="${ENTRY_POINTS:-$(cd "$(dirname "$0")" && pwd)/entry-points.txt}"
    grep -qE '^[a-z2-7]{56}\.onion$' "$LIST" 2>/dev/null || { echo "No entry point is known."; exit 1; }
    command -v tor >/dev/null || { echo "Install Tor first. On Ubuntu: sudo apt install tor"; exit 1; }
    mkdir -p "$T"; chmod 700 "$T"; touch "$T/on" "$LINKS"
    while read -r A; do grep -qxF "$A" "$LINKS" || echo "$A" >> "$LINKS"; done < <(grep -E '^[a-z2-7]{56}\.onion$' "$LIST")
    echo "Ready to join through Tor. Open the wallet or node, or close it and open it again. The first link can take a few minutes." ;;
  tor)
    case "${1:-}" in
      on) command -v tor >/dev/null || { echo "Install Tor first. On Ubuntu: sudo apt install tor"; exit 1; }
        mkdir -p "$T"; chmod 700 "$T"; touch "$T/on"; echo "Tor mode is on. Close the wallet or node and open it again." ;;
      off) rm -f "$T/on"; echo "Tor mode is off. Close the wallet or node and open it again." ;;
      "") if [ -e "$T/on" ]; then echo "Tor mode: on"; else echo "Tor mode: off"; fi
        cli getnetworkinfo 2>/dev/null | grep -oE '[a-z2-7]{56}\.onion' | sort -u | sed 's/^/Address of this computer: /' || echo "No Tor address now." ;;
      *) echo "Usage: tor [on|off]"; exit 2 ;;
    esac ;;
  peers) cli getpeerinfo | grep -E '"(addr|subver|synced_blocks)"' || echo "No linked node yet." ;;
  cli) cli ${1+"$@"} ;;
  *) sed -n '2,14p' "$0"; exit 2 ;;
esac
