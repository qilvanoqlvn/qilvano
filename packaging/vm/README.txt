QILVANO ON AN OLDER INTEL MAC

Experimental, without an independent audit. Do not risk what you cannot lose.

macOS is not changed: Qilvano runs in a small Ubuntu, in a window of the free
program VirtualBox. You need 8 GB of memory and 20 GB of free space.

1. Copy this folder, named "Qilvano-Mac", to the Desktop of the Mac.
2. Open the Terminal application (Cmd + Space, type Terminal).
3. Paste this line, then press Enter:

bash ~/Desktop/Qilvano-Mac/installer.sh

4. The first time, the VirtualBox installer opens. Double-click VirtualBox.pkg
   and follow the steps. The Mac asks for your password: type it yourself and
   never send it to anyone. If it mentions a blocked extension, allow "Oracle"
   in System Preferences > Security, then restart the Mac.
5. Paste the same line again. The Qilvano window opens by itself. It joins
   the network through Tor, so other people do not see your Internet address. The first link can take a few minutes: "Linked computers" shows it.

To open Qilvano later: the same line.
To close it: the "Shut down" button at the bottom of the Qilvano window.
Do not delete the "Qilvano" machine in VirtualBox: the wallet is inside.
An older machine made for tests must be deleted first: its coins do not exist
on the real network.
