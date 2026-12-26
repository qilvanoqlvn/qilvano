#!/bin/bash
# Runs as root inside an existing Qilvano virtual machine, from the update disc:
#   sudo mount /dev/sr0 /mnt; sudo bash /mnt/update.sh
# Replaces the programs only. The wallet in /home/qilvano/.qilvano is copied first and never changed here.
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"; HOMEQ=/home/qilvano; NEW=/opt/qilvano.new
[ "$(id -u)" = 0 ] || { echo "Use: sudo bash $0"; exit 1; }
(cd "$SRC" && sha256sum -c --quiet SHA256SUMS) || { echo "The update disc is damaged. Nothing was changed."; exit 1; }
rm -rf "$NEW"; mkdir "$NEW"
tar -xzf "$SRC/qilvano.tgz" -C "$NEW" --no-same-owner; chmod -R go-w "$NEW"
"$NEW/bin/qilvanod" -testnet -version | head -1
# Tor hides the Internet address. It runs only when Tor mode is on.
if ! command -v tor >/dev/null; then
  if DEBIAN_FRONTEND=noninteractive dpkg -i "$SRC"/*.deb >/var/log/qilvano-tor.log 2>&1; then systemctl disable -q --now tor 2>/dev/null || true; echo "Tor installed."
  else echo "Tor could not be installed (see /var/log/qilvano-tor.log). Nothing was changed in Qilvano."; exit 1; fi
fi
echo "Closing the wallet..."
sudo -u qilvano QILVANO_BIN=/opt/qilvano/bin /opt/qilvano/scripts/qilvano.sh cli stop >/dev/null 2>&1 || true
for _ in $(seq 60); do pgrep -x qilvano-qt >/dev/null || break; sleep 1; done
if pgrep -x qilvano-qt >/dev/null; then echo "The wallet did not close. Close its window and run this again. Nothing was changed."; exit 1; fi
if [ -d "$HOMEQ/.qilvano/testnet/wallets" ]; then
  B="$HOMEQ/wallet-backup-$(date +%Y%m%d-%H%M%S)"
  cp -a "$HOMEQ/.qilvano/testnet/wallets" "$B"; chmod 700 "$B"; echo "Copy of the wallet: $B"
else
  echo "No wallet folder was found to copy. Nothing was changed."; exit 1
fi
rm -rf /opt/qilvano.old; mv /opt/qilvano /opt/qilvano.old; mv "$NEW" /opt/qilvano
install -m 755 "$SRC/session.sh" /usr/local/bin/qilvano-session
install -o qilvano -g qilvano -m 644 "$SRC/tint2rc" "$HOMEQ/.config/tint2/tint2rc"
if [ -f "$SRC/links" ]; then
  install -d -o qilvano -g qilvano -m 700 "$HOMEQ/.qilvano/tor"
  install -o qilvano -g qilvano -m 600 "$SRC/links" "$HOMEQ/.qilvano/tor/links"
  sudo -u qilvano touch "$HOMEQ/.qilvano/tor/on"; echo "Tor mode is on."
fi
sync; echo "Update done. Restarting in 5 seconds..."
sleep 5; [ -n "${NO_REBOOT:-}" ] || systemctl reboot
