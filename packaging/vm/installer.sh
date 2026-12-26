#!/bin/bash
# Installs the ready-made Qilvano virtual machine on an Intel Mac too old for a native build.
# Run it again at any time: it continues where it stopped, or just opens the machine.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; VM=Qilvano
VBOX_FILE=VirtualBox-7.1.18-173720-OSX.dmg
VBOX_SHA=174820ee0e3251c612439a907c3c1dac1d5e1f1c2fd27b17afdde1b400db2be5
stop() { echo; echo "STOPPED: $*"; exit 1; }

if [ "$(uname)" = Darwin ]; then
  V="$(sw_vers -productVersion)"; RAM=$(($(sysctl -n hw.memsize) / 1073741824)); FREE=$(df -g "$HOME" | awk 'NR==2 {print $4}')
  echo "Mac $(uname -m), macOS $V, $RAM GB of memory, $FREE GB free"
  [ "$(uname -m)" = x86_64 ] || stop "this version is for Intel Macs."
  [ "${V%%.*}" -ge 11 ] || stop "macOS 11 or later is needed."
  [ "$RAM" -ge 8 ] || stop "8 GB of memory is needed."
fi
VBM="${VBM:-/usr/local/bin/VBoxManage}"
# Run it: a removed VirtualBox can leave this command behind without the application.
if ! "$VBM" --version >/dev/null 2>&1; then
  echo "VirtualBox is not installed. Downloading it from the official site..."
  D="$HOME/Downloads/$VBOX_FILE"
  [ -f "$D" ] || { curl -fL --retry 3 -o "$D.part" "https://download.virtualbox.org/virtualbox/7.1.18/$VBOX_FILE"; mv "$D.part" "$D"; }
  echo "$VBOX_SHA  $D" | shasum -a 256 -c - || { rm -f "$D"; stop "VirtualBox file refused, run this again."; }
  open "$D"
  stop "this is not an error. Double-click VirtualBox.pkg, install it, allow Oracle if the Mac asks, restart if it offers to, then run the same line again."
fi

if "$VBM" showvminfo "$VM" >/dev/null 2>&1; then
  if ! "$VBM" showvminfo "$VM" --machinereadable | grep -q '^VMState="running"'; then "$VBM" startvm "$VM" --type "${VMTYPE:-gui}"; fi
else
  [ "${FREE:-99}" -ge 20 ] || stop "20 GB of free space is needed (here: $FREE GB)."
  echo "Checking the disk..."
  (cd "$HERE" && shasum -a 256 -c Qilvano.vmdk.sha256) || stop "Qilvano.vmdk is damaged, copy it again."
  BASE="$("$VBM" list systemproperties | sed -n 's/^Default machine folder: *//p')"
  DISK="$BASE/$VM/$VM.vdi"
  # A disk without a machine is left by an interrupted install, before the first start.
  if [ -e "$DISK" ]; then stop "an older disk already exists: $DISK. Do not delete it if it holds a wallet."; fi
  echo "Creating the machine..."
  mkdir -p "$BASE/$VM"
  "$VBM" clonemedium disk "$HERE/Qilvano.vmdk" "$DISK" --format VDI
  "$VBM" createvm --name "$VM" --ostype Ubuntu_64 --basefolder "$BASE" --register
  "$VBM" modifyvm "$VM" --memory 2048 --cpus 2 --ioapic on --firmware bios --rtcuseutc on \
    --graphicscontroller vmsvga --vram 64 --mouse usbtablet --usbohci on --boot1 disk --boot2 none --boot3 none --boot4 none \
    --nic1 nat --nictype1 82540EM --natpf1 "qilvano,tcp,,27333,,27333"
  "$VBM" storagectl "$VM" --name SATA --add sata --controller IntelAhci --portcount 1 --bootable on
  "$VBM" storageattach "$VM" --storagectl SATA --port 0 --device 0 --type hdd --medium "$DISK"
  "$VBM" startvm "$VM" --type "${VMTYPE:-gui}" || stop "the machine was created but does not start. Allow Oracle in System Preferences > Security, restart the Mac and run the same line again."
fi
if [ "$(uname)" = Darwin ]; then
  echo; echo "Qilvano opens in a VirtualBox window."
  echo "Address of this Mac on the Wi-Fi: $(ipconfig getifaddr en0 || ipconfig getifaddr en1 || echo unknown)"
fi
