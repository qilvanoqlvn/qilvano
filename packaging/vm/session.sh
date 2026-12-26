#!/bin/bash
# Desktop buttons of the Qilvano virtual machine.
export QILVANO_BIN=/opt/qilvano/bin
Q=/opt/qilvano/scripts/qilvano.sh
ready() { "$Q" cli getblockcount >/dev/null 2>&1; }
case "$1" in
  start)
    xrandr -s 1280x800 2>/dev/null || true
    # A new machine joins the public test network, through Tor only. "tor off" in qilvano.sh goes back to direct links.
    [ -e "$HOME/.qilvano" ] || "$Q" join || true
    hsetroot -solid '#0b1026'; tint2 &
    exec "$0" wallet ;;
  wallet)
    if pgrep -x qilvano-qt >/dev/null; then exit 0; fi
    "$Q" wallet &
    for _ in $(seq 120); do ready && break; sleep 1; done
    # The first start creates this computer's own wallet.
    [ -d "$HOME/.qilvano/testnet/wallets/main" ] || [ -d "$HOME/.qilvano/testnet/wallets/principal" ] || "$Q" address >/dev/null
    # Save the chain to disk every minute: the window may be closed or the machine cut off at any time.
    while pgrep -x qilvano-qt >/dev/null; do "$Q" cli gettxoutsetinfo none >/dev/null 2>&1; sleep 60; done ;;
  status)
    if ready; then echo "Block $("$Q" cli getblockcount)  |  Linked computers: $("$Q" cli getconnectioncount)"; else echo "Wallet closed"; fi ;;
  mine) exec lxterminal --title="Qilvano miner" -e "$0" mine-here ;;
  mine-here)
    # Mining alone builds a separate chain that could later replace the other computer's chain.
    if ready && [ "$("$Q" cli getconnectioncount)" = 0 ]; then echo "No linked computer yet. Wait a few minutes, then try again."
    elif ready; then echo "Mining. Close this window to stop."; "$Q" mine; else echo "Open the wallet first."; fi
    read -r -p "Press Enter to close." ;;
  off)
    "$Q" cli stop >/dev/null 2>&1
    for _ in $(seq 60); do pgrep -x qilvano-qt >/dev/null || break; sleep 1; done
    exec systemctl poweroff ;;
esac
