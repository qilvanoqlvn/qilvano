# How to start

Qilvano is experimental. **Nobody independent has audited the code, and a small network can be attacked. Do not put in it what you cannot afford to lose.** There is no sale and no price, and nobody promises that the coins will ever be worth anything.

The Windows and Mac versions are on the [download page](https://github.com/qilvanoqlvn/qilvano/releases).

## 1. Open the wallet

| Your computer | What to do |
|---|---|
| Windows 11, 5 GB free | 1. Only once: open **Terminal (Admin)** with a right-click on the Start button, paste `wsl --install --no-distribution`, then restart. This installs WSL, a free Microsoft tool. 2. Download `Qilvano-Windows.wsl` (220 MB) from the [download page](https://github.com/qilvanoqlvn/qilvano/releases) and double-click it. 3. Open **Qilvano** in the Start menu and keep the text window open while you use the wallet |
| Intel Mac, macOS 11 or later, 8 GB of memory, 20 GB free | Download `Qilvano-Mac.zip` (560 MB) from the [download page](https://github.com/qilvanoqlvn/qilvano/releases), double-click it, move the `Qilvano-Mac` folder to the Desktop, open the Mac's Terminal and paste `bash ~/Desktop/Qilvano-Mac/installer.sh`. Qilvano runs in a VirtualBox window; macOS is not changed |
| Ubuntu 24.04, or Windows with Ubuntu (WSL2) | [Build it](BUILD.md), then run `bash scripts/qilvano.sh wallet` |

The Windows and Mac versions make their own wallet the first time. With `scripts/qilvano.sh`, the commands `address`, `balance` and `mine` make one if needed.

## Join the network

Links go through Tor, so other people do not see your Internet address. The Windows and Mac versions join by themselves the first time they open. On Ubuntu 24.04, or Windows with Ubuntu (WSL2):

1. Get the code with `git clone https://github.com/qilvanoqlvn/qilvano`, open the folder and [build it](BUILD.md).
2. Install Tor: `sudo apt install tor`
3. Join: `bash scripts/qilvano.sh join`
4. Open the wallet: `bash scripts/qilvano.sh wallet`. After a few minutes it has the blocks. `bash scripts/qilvano.sh peers`, in a second terminal, shows the link.

The entry point is `anyobpdvtjpmjh5r3n2pnajcfcvhkkdc33wuotqjvz3tboeahcfhhnad.onion`. `join` keeps it for the next starts.

With Ubuntu in WSL2, put `wsl -d Ubuntu-24.04 -u qilvano --` in front of the `bash` commands, and install Tor with `wsl -d Ubuntu-24.04 -u root -- apt install tor`.

**The entry point is one ordinary computer, and it is not always on.** If nothing links, try again later. Once linked, your wallet also learns the addresses of the other nodes. The network is very small: anyone with a strong machine can disturb it or reverse recent payments. To help, leave your node running or [run a second entry point](NODE_SETUP.md#running-an-entry-point-for-other-people).

## 2. Protect the wallet

1. **Settings > Encrypt Wallet** sets a password. Nobody can recover a lost password.
2. **File > Backup Wallet** saves a copy. Keep it on a USB stick, not only on this computer. In the Mac machine the copy stays inside the machine, so it does not protect you if the Mac breaks.
3. Never give your password, wallet file or private keys to anyone, including someone offering help.

## 3. Link another computer

A wallet alone shows no payments from others. Link it to at least one computer that already runs Qilvano.

- **Ubuntu:** `bash scripts/qilvano.sh connect ADDRESS`, then `bash scripts/qilvano.sh peers` to check.
- **Mac machine:** it is in Tor mode. Click **Terminal** and type `/opt/qilvano/scripts/qilvano.sh tor` to see its `.onion` address, then link to it from another computer in Tor mode.
- **Windows version:** it is in Tor mode. In PowerShell, `wsl -d Qilvano /opt/qilvano/scripts/qilvano.sh tor` shows its `.onion` address, and `connect ADDRESS` in place of `tor` links it to another one.
- Never type in **Window > Console** something that a stranger sends you: it can empty a wallet.

An ordinary link shows your IP address to the other computer. [Tor mode](NODE_SETUP.md#hiding-the-internet-address-with-tor) hides it, and is already on in the Windows and Mac versions.

## 4. Receive and send

- **Receive:** open **Receive**, click **Create new receiving address** and give that address to the sender. Addresses start with `qlvn1`.
- **Send:** open **Send**, paste the address, type the amount, check both, then confirm. A payment cannot be cancelled.
- Wait for confirmations. A block takes about one minute on average.

## 5. Mine

Link another computer first: a computer that mines alone builds its own separate chain, which can disappear later.

- **Mac machine:** click **Mine** at the bottom.
- **Ubuntu:** `bash scripts/qilvano.sh mine`, with the wallet open.
- **Windows version:** type `m` in the text window, then Enter.

Each block gives 5 QLVN, which can be spent after 100 more blocks. Mining uses electricity and warms the computer. There is no promise of profit.

## If something does not work

| What you see | What to do |
|---|---|
| Linked computers: 0 | Check that both wallets are open. Through Tor, wait two or three minutes |
| The balance looks too low | Wait until the wallet has received all blocks. Mining rewards stay "Immature" for 100 blocks |
| "Stop the node window first" | Another Qilvano is running. Close it, then try again |
| The Windows version does not open beside another Qilvano | Two Qilvano on one Windows computer share the same ports. Close the other one |
| It refuses to open after an older version | Versions before 32.2.0 were made for tests, on another chain. Remove them first: `wsl --unregister Qilvano` on Windows, or delete the machine in VirtualBox. Their coins do not exist on the main network |

More: [using a node](NODE_SETUP.md), [status of the project](../PROJECT_STATUS.md), [what was tested](TEST_REPORT.md).
