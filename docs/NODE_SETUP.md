# Using a Qilvano node

Qilvano runs in Ubuntu, on Windows through WSL2 (see `BUILD.md`). The scripts use the main network. `NETWORK=testnet` or `NETWORK=regtest` in front of a command selects a network for tests, with other coins and another folder.

On Windows, open PowerShell in the project folder. Keep this window open, it runs the node (Ctrl + C stops it):

```powershell
wsl -d Ubuntu-24.04 -u qilvano -- bash scripts/qilvano.sh node
```

In other PowerShell windows, in the same folder:

| Action | Command |
|---|---|
| New address | `wsl -d Ubuntu-24.04 -u qilvano -- bash scripts/qilvano.sh address` |
| Balance | `wsl -d Ubuntu-24.04 -u qilvano -- bash scripts/qilvano.sh balance` |
| Mine | `wsl -d Ubuntu-24.04 -u qilvano -- bash scripts/qilvano.sh mine` |
| Explorer, on http://127.0.0.1:8088 | `wsl -d Ubuntu-24.04 -u qilvano -- bash scripts/qilvano.sh explorer` |
| Any other command | `wsl -d Ubuntu-24.04 -u qilvano -- bash scripts/qilvano.sh cli help` |

On Linux, run `bash scripts/qilvano.sh ...` directly.

## The wallet with a window

Double-click `Qilvano Wallet.cmd` in the project folder. It contains its own node: stop the `node` window first. The commands `mine`, `balance` and `explorer` work while it is open.

## Good to know

A mining reward can be spent after 100 blocks. The wallet `main` made by this script **is not encrypted**: encrypt it before you receive coins, in the wallet window with **Settings > Encrypt Wallet**; a lost password cannot be recovered. `backupwallet` and `restorewallet` handle backups. The data is in `/home/qilvano/.qilvano`; deleting the Ubuntu distribution deletes it.

## Linking several computers

Tested between a Windows PC and an Intel Mac on one home network, directly and in Tor mode. Not yet tested between two homes over the Internet.

- PC and Mac on one network: install Qilvano on the Mac (see `BUILD.md`) and open the wallet there. On the PC, with the wallet open, run `wsl -d Ubuntu-24.04 -u qilvano -- bash scripts/qilvano.sh connect MAC_IP`, then `peers` instead of `connect MAC_IP` to check. The PC calls the Mac, so the Windows firewall needs no change. If the Mac asks to accept incoming connections for `qilvano-qt`, accept. Link again after each restart of the wallet.
- Older Intel Mac: see `packaging/vm/README.txt`. A new machine starts in Tor mode; for a direct link, first run `/opt/qilvano/scripts/qilvano.sh tor off` in its Terminal and open the wallet again.
- The other way round, a PC under WSL2 that receives connections must forward TCP port **17333** from Windows to Ubuntu and allow it in the firewall.
- Over the Internet: forward port 17333 of the router to this computer. **Never** forward the RPC port 17332.
- Behind carrier-grade NAT (4G, some fibre lines) incoming connections are impossible, but the node can connect to a reachable one. Tor mode, below, works there too.
- A node reachable over the Internet shows its IP address to the others, except in Tor mode.
- The network goes on without your computer only if other nodes **and** other miners stay active.

## Hiding the Internet address with Tor

In Tor mode, Qilvano speaks only through the Tor network. The other computers see a `.onion` address instead of your IP address, and the router needs no change. Install Tor once with `sudo apt install tor`, then use these with `scripts/qilvano.sh`:

| Action | Command |
|---|---|
| Turn it on or off, then open Qilvano again | `tor on`, `tor off` |
| Show the state and the address of this computer | `tor` |
| Link to another computer, kept for the next starts | `connect ADDRESS.onion` |

- All linked computers must be in Tor mode. Give your `.onion` address only to people who should link to you.
- The first link can take two minutes.
- If Tor is missing or does not start, Qilvano does not start. It never falls back to a direct link.
- Limits: your Internet provider can see that you use Tor. Tor does not hide what you write or publish elsewhere, and all payments stay readable in the public chain. The mode belongs to `scripts/qilvano.sh`: the Windows installer does not have it.

## Running an entry point for other people

A new wallet needs the address of one computer that is already in the network. `scripts/qilvano.sh` can run such an entry point beside the wallet:

| Action | Command |
|---|---|
| Run it (Ctrl + C stops it) | `entry node` |
| Link it to your wallet, once | `entry connect ADDRESS.onion`, with the address that `tor` shows |
| Show the address to give to others | `entry tor` |
| Check it | `entry peers`, `entry cli getblockcount` |

- It is always in Tor mode, has its own folder (`.qilvano-entry`) and its own `.onion` address, and cannot hold a wallet or coins.
- **Wait until it has all the blocks before giving its address to anyone.** Otherwise it may ask a newcomer for the chain, get nothing and wait until the next block is mined.
- It passes on the `.onion` addresses of the nodes it is linked to, your wallet's included, as every node does. It does not show IP addresses.
- When it is stopped, newcomers cannot join unless they know another computer. The addresses are lost if the folder is deleted.

## Costs

No subscription. What remains is electricity (a 30 W computer running all the time uses about 263 kWh a year), disk space, the Internet connection and hardware wear.
