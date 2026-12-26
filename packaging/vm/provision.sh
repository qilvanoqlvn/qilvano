#!/bin/bash
# Runs once as root inside the Ubuntu image, started by cloud-init (see build.sh).
# Leaves a small desktop that opens Qilvano Wallet. No wallet or key is put in the image.
set -euxo pipefail
SRC="$1"
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
K="$(uname -r)"
apt-get install -y -q --no-install-recommends "linux-modules-extra-$K" \
  xserver-xorg-core xserver-xorg-input-libinput xserver-xorg-video-vesa xserver-xorg-video-fbdev xinit x11-xserver-utils \
  lightdm lightdm-gtk-greeter openbox tint2 lxterminal hsetroot dbus-x11 fonts-dejavu-core adwaita-icon-theme xkb-data console-setup \
  libqt6widgets6t64 libqt6gui6t64 libqt6network6t64 libqt6dbus6t64 libqrencode4 libsqlite3-0 python3 systemd-timesyncd polkitd kmod initramfs-tools tor
# The extra graphics drivers belong to this exact kernel, so keep it.
apt-mark hold linux-image-virtual linux-virtual linux-image-"$K" 2>/dev/null || apt-mark hold linux-image-"$K"

# Tor is started by qilvano.sh when Tor mode is on.
systemctl disable tor

mkdir -p /opt/qilvano
tar -xzf "$SRC/qilvano.tgz" -C /opt/qilvano --no-same-owner
chmod -R go-w /opt/qilvano
install -m 755 "$SRC/session.sh" /usr/local/bin/qilvano-session

id qilvano 2>/dev/null || useradd -m -s /bin/bash -G adm,video,input qilvano
passwd -l qilvano
echo 'qilvano ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/90-qilvano; chmod 440 /etc/sudoers.d/90-qilvano
groupadd -f autologin; usermod -aG autologin qilvano
mkdir -p /etc/lightdm/lightdm.conf.d
printf '[Seat:*]\nautologin-user=qilvano\nautologin-session=openbox\nuser-session=openbox\nxserver-command=X -s 0 -dpms\n' > /etc/lightdm/lightdm.conf.d/50-qilvano.conf
echo /usr/sbin/lightdm > /etc/X11/default-display-manager
systemctl enable lightdm systemd-timesyncd; systemctl set-default graphical.target
mkdir -p /home/qilvano/.config/openbox /home/qilvano/.config/tint2
echo '/usr/local/bin/qilvano-session start &' > /home/qilvano/.config/openbox/autostart
cp "$SRC/tint2rc" /home/qilvano/.config/tint2/tint2rc
chown -R qilvano: /home/qilvano

LAYOUT=us VARIANT=mac ZONE=Etc/UTC
# shellcheck source=/dev/null
. "$SRC/settings"
printf 'XKBMODEL="pc105"\nXKBLAYOUT="%s"\nXKBVARIANT="%s"\nXKBOPTIONS=""\nBACKSPACE="guess"\n' "$LAYOUT" "$VARIANT" > /etc/default/keyboard
ln -sf "/usr/share/zoneinfo/$ZONE" /etc/localtime; echo "$ZONE" > /etc/timezone

# Any network card, and no waiting for a serial port or cloud service at boot.
touch /etc/cloud/cloud-init.disabled
rm -f /etc/netplan/*.yaml
printf 'network:\n  version: 2\n  ethernets:\n    any:\n      match: {name: "e*"}\n      dhcp4: true\n      optional: true\n' > /etc/netplan/01-qilvano.yaml
chmod 600 /etc/netplan/01-qilvano.yaml
printf 'GRUB_CMDLINE_LINUX_DEFAULT="quiet"\nGRUB_CMDLINE_LINUX=""\nGRUB_TERMINAL=console\nGRUB_TIMEOUT=1\n' > /etc/default/grub.d/99-qilvano.cfg
# Cloud images first try to boot without an initramfs, which only works on virtio disks. VirtualBox needs the SATA driver.
rm -f /etc/default/grub.d/40-force-partuuid.cfg
update-initramfs -u -k "$K"
lsinitramfs "/boot/initrd.img-$K" | grep '/ahci\.ko'
update-grub
grep -q "initrd.*/initrd.img-$K" /boot/grub/grub.cfg

# Nothing listens for remote logins, and each copy gets its own identity.
apt-get purge -y -q openssh-server snapd 2>/dev/null || true
apt-get autoremove -y -q; apt-get clean
rm -rf /etc/ssh/ssh_host_* /var/lib/apt/lists/* /var/lib/systemd/random-seed /root/.ssh /home/ubuntu/.ssh
passwd -l ubuntu 2>/dev/null || true
truncate -s 0 /etc/machine-id; rm -f /var/lib/dbus/machine-id
ldd /opt/qilvano/bin/qilvano-qt | grep "not found" && exit 1
# Even "-version" makes a data folder: use a temporary one. A machine without its own folder knows that it is new.
D="$(sudo -u qilvano mktemp -d)"; sudo -u qilvano env HOME="$D" /opt/qilvano/bin/qilvanod -testnet -version | head -1; rm -rf "$D"
test ! -e /home/qilvano/.qilvano
sync; fstrim -av
echo QILVANO_PROVISION_OK
