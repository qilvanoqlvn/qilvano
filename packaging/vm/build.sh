#!/usr/bin/env bash
# Build the virtual machine disk on Linux with KVM: build.sh <work-dir> <qilvano-bin-dir>
# Keyboard and clock of the machine: VM_LAYOUT (default us), VM_VARIANT (mac), VM_ZONE (Etc/UTC).
# <work-dir> must hold the official Ubuntu 24.04 minimal cloud image, already checked against Ubuntu's signed SHA256SUMS.
set -euo pipefail
export TZ=UTC # file dates in the packages must not depend on the place of the build
W="$1"; BIN="$2"; HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$HERE/../.."
S="$W/seed"; rm -rf "$S"; mkdir -p "$S/pkg/bin"
cp "$HERE"/{provision.sh,session.sh,tint2rc} "$S/"
printf 'LAYOUT=%q\nVARIANT=%q\nZONE=%q\n' "${VM_LAYOUT:-us}" "${VM_VARIANT-mac}" "${VM_ZONE:-Etc/UTC}" > "$S/settings"
for p in qilvanod qilvano-cli qilvano-qt; do strip -o "$S/pkg/bin/$p" "$BIN/$p"; done
cp -r "$ROOT/scripts" "$ROOT/apps" "$ROOT/LICENSE" "$S/pkg/"; cp "$ROOT/qilvano-core/COPYING" "$S/pkg/"
rm -rf "$S/pkg/apps/__pycache__"; chmod +x "$S"/pkg/scripts/*.sh
tar -C "$S/pkg" --owner=0 --group=0 --numeric-owner -czf "$S/qilvano.tgz" .; rm -rf "$S/pkg"
echo 'instance-id: qilvano-build' > "$S/meta-data"
cat > "$S/user-data" <<'YAML'
#cloud-config
hostname: qilvano
preserve_hostname: false
runcmd:
  - mkdir -p /mnt/seed
  - mount -o ro /dev/disk/by-label/cidata /mnt/seed
  - bash /mnt/seed/provision.sh /mnt/seed > /dev/ttyS1 2>&1 || echo QILVANO_PROVISION_FAILED > /dev/ttyS1
  - umount /mnt/seed
power_state: {mode: poweroff, timeout: 60}
YAML
# Tor for the update disc, from the signed Ubuntu 24.04 archive of this computer (which must run 24.04 too).
# LINKS: optional file of .onion addresses. The updated machine then links to them through Tor.
mkdir -p "$W/debs"; (cd "$W/debs" && rm -f ./*.deb && apt-get download -q tor libevent-2.1-7t64)
# Update disc for machines that already exist. It replaces the programs, never the wallet.
U="$W/update"; rm -rf "$U"; mkdir "$U"; cp "$HERE"/{update.sh,session.sh,tint2rc} "$S/qilvano.tgz" "$W"/debs/*.deb "$U/"
[ -z "${LINKS:-}" ] || cp "$LINKS" "$U/links"
(cd "$U" && sha256sum -- * > SHA256SUMS)
genisoimage -quiet -output "$W/Qilvano-update.iso" -volid QILVANO -joliet -rock "$U"
(cd "$W" && sha256sum Qilvano-update.iso > Qilvano-update.iso.sha256)
[ -z "${UPDATE_ONLY:-}" ] || { ls -l "$W/Qilvano-update.iso"; exit 0; }
genisoimage -quiet -output "$W/seed.iso" -volid cidata -joliet -rock "$S"
cp "$W/ubuntu-24.04-minimal-cloudimg-amd64.img" "$W/disk.qcow2"
qemu-img resize -q "$W/disk.qcow2" 16G
qemu-system-x86_64 -enable-kvm -cpu host -smp 2 -m 1536 -display none -serial "file:$W/console.log" -serial "file:$W/build.log" \
  -drive "file=$W/disk.qcow2,if=virtio,discard=unmap,detect-zeroes=unmap" -drive "file=$W/seed.iso,media=cdrom" \
  -nic user,model=virtio-net-pci
grep -q QILVANO_PROVISION_OK "$W/build.log" || { tail -40 "$W/build.log"; exit 1; }
rm -f "$W/Qilvano.vmdk"
qemu-img convert -O vmdk -o subformat=streamOptimized "$W/disk.qcow2" "$W/Qilvano.vmdk"
ls -l "$W/Qilvano.vmdk"
