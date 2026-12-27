#!/usr/bin/env bash
# Build Qilvano for Windows as a WSL system, on Linux with KVM: build.sh <work-dir> <qilvano-bin-dir>
# Windows opens it with Microsoft's own signed tools, so no unsigned Windows program is involved.
# <work-dir> must hold the official Ubuntu 24.04 minimal cloud image, already checked against Ubuntu's signed SHA256SUMS.
set -euo pipefail
export TZ=UTC # file dates in the packages must not depend on the place of the build
W="$1"; BIN="$2"; HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$HERE/../.."
S="$W/seed"; rm -rf "$S"; mkdir -p "$S/pkg/bin"
cp "$HERE"/{provision.sh,start.sh} "$S/"; cp "$ROOT/qilvano-core/src/qt/res/icons/bitcoin.ico" "$S/qilvano.ico"
for p in qilvanod qilvano-cli qilvano-qt; do strip -o "$S/pkg/bin/$p" "$BIN/$p"; done
cp -r "$ROOT/scripts" "$ROOT/apps" "$ROOT/LICENSE" "$S/pkg/"; cp "$ROOT/qilvano-core/COPYING" "$S/pkg/"
rm -rf "$S/pkg/apps/__pycache__"; chmod +x "$S"/pkg/scripts/*.sh
tar -C "$S/pkg" --owner=0 --group=0 --numeric-owner -czf "$S/qilvano.tgz" .; rm -rf "$S/pkg"
echo 'instance-id: qilvano-build' > "$S/meta-data"
cat > "$S/user-data" <<'YAML'
#cloud-config
hostname: qilvano
runcmd:
  - mkdir -p /run/seed
  - mount -o ro /dev/disk/by-label/cidata /run/seed
  # A service of its own, because the script removes cloud-init.
  - systemd-run --no-block sh -c 'bash /run/seed/provision.sh /run/seed > /dev/ttyS1 2>&1 || echo QILVANO_PROVISION_FAILED > /dev/ttyS1; sync; sleep 1; echo o > /proc/sysrq-trigger'
YAML
genisoimage -quiet -output "$W/seed.iso" -volid cidata -joliet -rock "$S"
cp "$W/ubuntu-24.04-minimal-cloudimg-amd64.img" "$W/disk.qcow2"; qemu-img resize -q "$W/disk.qcow2" 16G
rm -f "$W/out.raw" "$W/build.log"; truncate -s 3G "$W/out.raw"
timeout 600 qemu-system-x86_64 -enable-kvm -cpu host -smp 2 -m 1536 -display none -serial "file:$W/console.log" -serial "file:$W/build.log" \
  -drive "file=$W/disk.qcow2,if=none,id=root" -device virtio-blk-pci,drive=root,bootindex=1 -drive "file=$W/seed.iso,media=cdrom" \
  -drive "file=$W/out.raw,format=raw,if=none,id=out" -device virtio-blk-pci,drive=out,serial=out \
  -nic user,model=virtio-net-pci
N="$(sed -n 's/^QILVANO_PROVISION_OK \([0-9]*\).*/\1/p' "$W/build.log")"
[ -n "$N" ] || { tail -40 "$W/build.log"; exit 1; }
head -c "$N" "$W/out.raw" > "$W/Qilvano-Windows.wsl"; rm -f "$W/out.raw" "$W/disk.qcow2"
gzip -t "$W/Qilvano-Windows.wsl"
(cd "$W" && sha256sum Qilvano-Windows.wsl > Qilvano-Windows.wsl.sha256); ls -l "$W/Qilvano-Windows.wsl"
