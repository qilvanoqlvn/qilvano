# API

## Node RPC

JSON-RPC on `127.0.0.1` only: main network 17332, testnet 27332, regtest 37332. Authentication uses the `.cookie` file of the data directory. Never expose this port to the Internet: it can spend wallet funds. The methods are those of Bitcoin Core v32.2; run `qilvano-cli help`.

| Need | Method |
|---|---|
| Payment address | `getnewaddress "order-123"` |
| Received amount with N confirmations | `getreceivedbyaddress ADDRESS N` |
| Transaction and confirmations | `gettransaction TXID` |
| Fee estimate | `estimatesmartfee 6` |
| Payment notification | start `qilvanod` with `-walletnotify=COMMAND` (`%s` is the txid) |

A shop or Telegram bot should run its own node, create one address per order and wait for confirmations. Amounts must be handled as decimals, never floating point. No shop or bot integration has been built yet.

## Explorer

Read-only, on `127.0.0.1:8088`: `/api/status`, `/api/block/<height|hash>`, `/api/tx/<txid>`, `/api/address/<address>`. Address pages show the confirmed balance and unspent outputs, not the full history. They scan the whole UTXO set, which will become slow on a large chain.
