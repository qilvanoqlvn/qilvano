#!/bin/bash
# Runs once as root inside the Ubuntu image, started by cloud-init (see build.sh).
# Turns it into a WSL system that opens Qilvano Wallet. No wallet or key is put in it.
set -euxo pipefail
SRC="$1"
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get install -y -q --no-install-recommends fonts-dejavu-core adwaita-icon-theme xkb-data ca-certificates procps \
  libqt6widgets6t64 libqt6gui6t64 libqt6network6t64 libqt6dbus6t64 libqrencode4 libsqlite3-0 python3 tor
# WSL brings its own kernel, network and start-up. Nothing listens for remote logins.
ln -sf /bin/true /usr/bin/linux-check-removal
# Removing cloud-init must not stop the service that runs this script.
printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d; chmod 755 /usr/sbin/policy-rc.d
mapfile -t OUT < <(dpkg-query -W -f='${db:Status-Abbrev} ${Package}\n' | sed -n 's/^ii  *//p' | grep -E '^(linux-(image|modules|virtual|headers)|grub|shim|initramfs-tools$|cloud-|openssh-server|snapd$)')
apt-get purge -y -q --allow-remove-essential "${OUT[@]}"
apt-get autoremove -y -q --purge; apt-get clean; rm -f /usr/sbin/policy-rc.d
systemctl disable tor || true

mkdir -p /opt/qilvano /usr/lib/wsl
tar -xzf "$SRC/qilvano.tgz" -C /opt/qilvano --no-same-owner
chmod -R go-w /opt/qilvano
install -m 755 "$SRC/start.sh" /usr/local/bin/qilvano-start
install -m 644 "$SRC/qilvano.ico" /usr/lib/wsl/qilvano.ico

userdel -r ubuntu || true
useradd -m -u 1000 -s /bin/bash qilvano; passwd -l qilvano; passwd -l root
printf '\n# Opening "Qilvano" in Windows starts the wallet. "wsl -d Qilvano COMMAND" does not.\n[ -t 0 ] && [ -z "${QILVANO_STARTED:-}" ] && qilvano-start\n' >> /home/qilvano/.profile

printf '[user]\ndefault=qilvano\n[boot]\nsystemd=false\n[network]\nhostname=qilvano\n[interop]\nappendWindowsPath=false\n' > /etc/wsl.conf
printf '[oobe]\ndefaultUid=1000\ndefaultName=Qilvano\n[shortcut]\nenabled=true\nicon=/usr/lib/wsl/qilvano.ico\n[windowsterminal]\nenabled=true\n' > /etc/wsl-distribution.conf
chmod 644 /etc/wsl.conf /etc/wsl-distribution.conf
: > /etc/fstab; echo qilvano > /etc/hostname; printf '127.0.0.1 localhost qilvano\n' > /etc/hosts
ln -sf /usr/share/zoneinfo/Etc/UTC /etc/localtime; echo Etc/UTC > /etc/timezone
rm -rf /etc/ssh/ssh_host_* /etc/resolv.conf /etc/netplan /var/lib/cloud /var/lib/apt/lists/* /var/lib/systemd/random-seed /root/.ssh /root/.bash_history
truncate -s 0 /etc/machine-id; rm -f /var/lib/dbus/machine-id

ldd /opt/qilvano/bin/qilvano-qt | grep "not found" && exit 1
# Even "-version" makes a data folder: use a temporary one.
D="$(mktemp -d)"; HOME="$D" /opt/qilvano/bin/qilvanod -testnet -version | head -1; rm -rf "$D"
test ! -e /home/qilvano/.qilvano; test ! -e /root/.qilvano
O=/dev/disk/by-id/virtio-out
tar -C / --one-file-system --numeric-owner --exclude='./boot/*' --exclude='./lib/modules/*' --exclude='./usr/lib/modules/*' --exclude='./tmp/*' \
  --exclude='./var/tmp/*' --exclude='./var/log/*' --exclude='./var/cache/*' --exclude='./run/*' --exclude='./lost+found' -cf - . 2>/dev/ttyS1 \
  | gzip -n -6 | tee >(wc -c > /run/size) | dd of="$O" bs=1M iflag=fullblock conv=notrunc status=none
sync; sleep 1
echo "QILVANO_PROVISION_OK $(cat /run/size) "
