#!/usr/bin/env python3
"""Qilvano Explorer: read-only local block explorer. Needs a node started with -txindex=1.

Open http://127.0.0.1:8088. JSON API: /api/status, /api/block/<height|hash>, /api/tx/<txid>, /api/address/<address>
"""
import argparse, html, json, re, threading, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from qilvanorpc import Node, RPCError

HEX = re.compile(r"[0-9a-f]{64}\Z")
STYLE = """:root{color-scheme:dark}body{margin:0;background:#0a1128;color:#eef2f9;font:16px/1.5 system-ui,sans-serif}
main{max-width:1000px;margin:auto;padding:20px}a{color:#b9cdf5}h1{font-size:24px}h1 a{text-decoration:none;color:#fff}
input,button{font:inherit;padding:9px 12px;border-radius:6px;border:1px solid #53617f;background:#131d3b;color:#fff}
input{width:min(560px,65%)}button{background:#d5dbe6;color:#0a1128}table{width:100%;border-collapse:collapse;margin:14px 0 28px}
td,th{padding:8px;border-bottom:1px solid #263358;text-align:left;overflow-wrap:anywhere;vertical-align:top}th{color:#aeb9ce;font-weight:500}
.note{color:#aeb9ce}"""


class Explorer:
    def __init__(self, node):
        self.node, self.scan = node, threading.Lock()

    def status(self):
        n, chain = self.node, self.node.getblockchaininfo()
        tip = chain["blocks"]
        recent = [self.node.getblock(n.getblockhash(h)) for h in range(tip, max(-1, tip - 10), -1)]
        return {"network": chain["chain"], "height": tip, "difficulty": chain["difficulty"],
                "estimated_hashrate": n.getnetworkhashps(), "supply": n.gettxoutsetinfo("none")["total_amount"],
                "peers": n.getconnectioncount(), "mempool": n.getrawmempool()[:20],
                "blocks": [{k: b[k] for k in ("height", "hash", "time", "nTx")} for b in recent]}

    def block(self, key):
        if key.isdigit() and len(key) < 10:
            key = self.node.getblockhash(int(key))
        if not HEX.match(key):
            raise ValueError("invalid block reference")
        b, stats = self.node.getblock(key), None
        if b["height"]:
            s = self.node.getblockstats(key, ["subsidy", "totalfee"])
            stats = {k: f"{v // 10**8}.{v % 10**8:08d}" for k, v in s.items()}
        return {**{k: b.get(k) for k in ("height", "hash", "previousblockhash", "nextblockhash", "time", "confirmations",
                                         "difficulty", "nonce", "merkleroot", "size", "tx")}, "amounts": stats}

    def tx(self, txid):
        if not HEX.match(txid):
            raise ValueError("invalid transaction id")
        t = self.node.getrawtransaction(txid, 2)
        return {"txid": t["txid"], "blockhash": t.get("blockhash"), "confirmations": t.get("confirmations", 0),
                "fee": t.get("fee"), "vsize": t["vsize"],
                "inputs": [{"coinbase": True} if "coinbase" in i else {"txid": i["txid"], "vout": i["vout"]} for i in t["vin"]],
                "outputs": [{"n": o["n"], "value": o["value"], "address": o["scriptPubKey"].get("address")} for o in t["vout"]]}

    def address(self, address):
        if not self.node.validateaddress(address)["isvalid"]:
            raise ValueError("invalid address")
        with self.scan:  # the node allows one scan at a time
            r = self.node.scantxoutset("start", [f"addr({address})"])
        return {"address": address, "confirmed_balance": r["total_amount"], "at_height": r["height"],
                "unspent": [{k: u[k] for k in ("txid", "vout", "amount", "height")} for u in r["unspents"]]}


def render(value, key=""):
    if isinstance(value, dict):
        return "<table>" + "".join(f"<tr><th>{html.escape(k.replace('_', ' '))}</th><td>{render(v, k)}</td></tr>" for k, v in value.items()) + "</table>"
    if isinstance(value, list):
        return "".join(f"<div>{render(v, key)}</div>" for v in value) or "none"
    text = html.escape("-" if value is None else str(value))
    kind = {"hash": "block", "blockhash": "block", "previousblockhash": "block", "nextblockhash": "block",
            "txid": "tx", "tx": "tx", "mempool": "tx", "address": "address"}.get(key)
    return f'<a href="/{kind}/{text}">{text}</a>' if kind and value else text


def handler(explorer):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            url = urllib.parse.urlsplit(self.path)
            parts = [urllib.parse.unquote(p) for p in url.path.split("/") if p]
            api = parts[:1] == ["api"]
            parts, status = parts[api:], 200
            try:
                if parts == ["search"]:
                    q = urllib.parse.parse_qs(url.query).get("q", [""])[0].strip()
                    kind = "block" if q.isdigit() else "address"
                    if HEX.match(q):
                        try:
                            explorer.node.getblockheader(q); kind = "block"
                        except RPCError:
                            kind = "tx"
                    self.send_response(303)
                    self.send_header("Location", f"/{kind}/{urllib.parse.quote(q, safe='')}")
                    self.end_headers()
                    return
                if parts in ([], ["status"]):
                    data = explorer.status()
                elif len(parts) == 2 and parts[0] in ("block", "tx", "address"):
                    data = getattr(explorer, parts[0])(parts[1])
                else:
                    status, data = 404, {"error": "page not found"}
            except (ValueError, RPCError) as error:
                status, data = 404, {"error": str(error)}
            except OSError:
                status, data = 503, {"error": "the Qilvano node is not reachable"}
            if api:
                body, kind = json.dumps(data), "application/json"
            else:
                body = (f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
                        f'<title>Qilvano Explorer</title><style>{STYLE}</style><main><h1><a href="/">Qilvano Explorer</a></h1>'
                        f'<p class="note">Experimental network. Nothing promises that these coins have any value.</p>'
                        f'<form action="/search"><input name="q" aria-label="Search" placeholder="Block, transaction or address" required> '
                        f'<button>Search</button></form>{render(data)}</main></html>')
                kind = "text/html"
            raw = body.encode()
            self.send_response(status)
            for k, v in (("Content-Type", kind + "; charset=utf-8"), ("Content-Length", str(len(raw))),
                         ("X-Content-Type-Options", "nosniff"),
                         ("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'")):
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(raw)

        def log_message(self, *args):
            pass
    return Handler


def serve(node, port=8088):
    return ThreadingHTTPServer(("127.0.0.1", port), handler(Explorer(node)))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--network", choices=["main", "testnet", "regtest"], default="main")
    p.add_argument("--datadir"); p.add_argument("--rpcport", type=int); p.add_argument("--port", type=int, default=8088)
    a = p.parse_args()
    print(f"Qilvano Explorer: http://127.0.0.1:{a.port}")
    serve(Node(a.network, a.datadir, a.rpcport), a.port).serve_forever()
