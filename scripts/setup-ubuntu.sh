#!/usr/bin/env bash
# Run as root inside the WSL2 Ubuntu 24.04 distribution: build tools and an unprivileged build user.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get install -y -q --no-install-recommends build-essential cmake ninja-build ccache pkgconf \
  python3 libboost-dev libsqlite3-dev \
  qt6-base-dev qt6-tools-dev qt6-l10n-tools qt6-tools-dev-tools qt6-wayland libqrencode-dev qt6-translations-l10n fonts-dejavu-core
id qilvano >/dev/null 2>&1 || useradd -m -s /bin/bash qilvano
