QILVANO FOR WINDOWS - TEST VERSION

The coins have no value and the software has not had an independent audit.

You need: Windows 11, 4 GB of free memory, 5 GB of free space.

1. Only once: right-click the Start button, open "Terminal (Admin)", paste
      wsl --install --no-distribution
   and restart the computer. This installs WSL, a free Microsoft tool.
2. Double-click Qilvano-Windows.wsl and wait.
3. Open "Qilvano" in the Start menu. A text window opens first, then the
   wallet. Keep the text window open while you use the wallet.

Qilvano joins the public test network by itself, through Tor. The first link
can take a few minutes.

Protect the wallet: Settings > Encrypt Wallet, then File > Backup Wallet.
Your Windows disk is in /mnt/c when you choose where to save the copy.

Remove everything, wallet and coins included: wsl --unregister Qilvano
