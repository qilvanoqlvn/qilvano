#!/bin/bash
# On the Mac: puts the update disc in the existing Qilvano virtual machine and opens it. The machine's disk is not replaced.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; VM=Qilvano; ISO="$HERE/Qilvano-update.iso"
VBM="${VBM:-/usr/local/bin/VBoxManage}"
stop() { echo; echo "STOPPED: $*"; exit 1; }
"$VBM" showvminfo "$VM" >/dev/null 2>&1 || stop "there is no Qilvano machine on this Mac. Use installer.sh."
(cd "$HERE" && shasum -a 256 -c Qilvano-update.iso.sha256) || stop "Qilvano-update.iso is damaged, copy it again."
STATE="$("$VBM" showvminfo "$VM" --machinereadable | sed -n 's/^VMState="\(.*\)"$/\1/p')"
case "$STATE" in poweroff|aborted) ;; *) stop "close Qilvano first with the button at the bottom of its window, then run the same line again." ;; esac
"$VBM" storagectl "$VM" --name SATA --portcount 2
"$VBM" storageattach "$VM" --storagectl SATA --port 1 --device 0 --type dvddrive --medium "$ISO"
"$VBM" startvm "$VM" --type "${VMTYPE:-gui}"
echo; echo "In the Qilvano window, click Terminal, type this line, then press Enter:"
echo; echo "    sudo mount /dev/sr0 /mnt; sudo bash /mnt/update.sh"; echo
echo "The wallet is kept. Qilvano restarts by itself at the end."
