#!/bin/bash
# The window that opens with "Qilvano" in the Windows start menu.
export QILVANO_BIN=/opt/qilvano/bin QILVANO_STARTED=1
Q=/opt/qilvano/scripts/qilvano.sh; LOG="$HOME/.qilvano-start.log"
ready() { "$Q" cli getblockcount >/dev/null 2>&1; }
running() { pgrep -x qilvano-qt >/dev/null; }
open_wallet() {
  running && return 0
  echo "Opening Qilvano Wallet..."
  # Its own session: Ctrl+C in this window must not cut the wallet off.
  setsid "$Q" wallet > "$LOG" 2>&1 < /dev/null &
  local i
  for i in $(seq 60); do ready && break; sleep 1; if [ "$i" -gt 10 ] && ! running; then break; fi; done
  if ! ready; then echo "The wallet did not open:"; tail -5 "$LOG"; return 1; fi
  # The first start creates this computer's own wallet.
  [ -d "$HOME/.qilvano/wallets/main" ] || "$Q" address >/dev/null
}
status() { if ready; then echo "Block $("$Q" cli getblockcount), linked computers: $("$Q" cli getconnectioncount)"; else echo "The wallet is closed."; fi; }
close_wallet() { "$Q" cli stop >/dev/null 2>&1; for _ in $(seq 60); do running || return 0; sleep 1; done; }

echo; echo "Qilvano. Experimental, without an independent audit: do not risk what you cannot lose."
# A new computer joins the network, through Tor only.
[ -e "$HOME/.qilvano" ] || "$Q" join >/dev/null || echo "The network could not be set up."
open_wallet && printf '\nThe wallet is open. Keep this window open while you use it.\nThe first link can take a few minutes.\nProtect your coins: Settings > Encrypt Wallet, then File > Backup Wallet.\n'
while true; do
  printf '\n  s  state     m  mine     o  open the wallet     q  close everything\n'
  read -r -p "Letter, then Enter: " C || { close_wallet; exit 0; }
  case "$C" in
    s) status ;;
    o) open_wallet && echo "The wallet is open." ;;
    m)
      # Mining alone builds a separate chain that could later replace the other computers' chain.
      if ! ready; then echo "Open the wallet first."
      elif [ "$("$Q" cli getconnectioncount)" = 0 ]; then echo "No linked computer yet. Wait a few minutes, then try again."
      else echo "Mining. Press Ctrl+C to stop."; trap : INT; "$Q" mine; trap - INT; fi ;;
    q) echo "Closing..."; close_wallet; exit 0 ;;
    shell) break ;;
  esac
done
