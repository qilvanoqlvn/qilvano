"""Minimal authenticated JSON-RPC client for a local Qilvano node (cookie authentication)."""
import base64, http.client, json, os, pathlib, sys

RPC_PORTS = {"main": 17332, "testnet": 27332, "regtest": 37332}


def default_datadir():
    """Same default folders as GetDefaultDataDir() in the node."""
    if os.name == "nt":
        return pathlib.Path(os.environ["LOCALAPPDATA"], "Qilvano")
    if sys.platform == "darwin":
        return pathlib.Path.home() / "Library/Application Support/Qilvano"
    return pathlib.Path.home() / ".qilvano"


class RPCError(Exception):
    def __init__(self, error):
        super().__init__(error.get("message"))
        self.code = error.get("code")


class Node:
    def __init__(self, network="regtest", datadir=None, port=None, wallet=None, timeout=120):
        base = pathlib.Path(datadir or default_datadir())
        self.cookie = (base if network == "main" else base / network) / ".cookie"  # as in Bitcoin Core
        self.port, self.timeout = port or RPC_PORTS[network], timeout
        self.path = f"/wallet/{wallet}" if wallet else "/"

    def call(self, method, *params):
        auth = base64.b64encode(self.cookie.read_bytes().strip()).decode()
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=self.timeout)
        try:
            conn.request("POST", self.path, json.dumps({"id": 1, "method": method, "params": params}),
                         {"Authorization": "Basic " + auth, "Content-Type": "application/json"})
            reply = conn.getresponse()
            body = reply.read()
        finally:
            conn.close()
        if reply.status == 401:
            raise ConnectionError("RPC authentication refused")
        data = json.loads(body, parse_float=str)  # amounts stay exact decimal strings
        if data.get("error"):
            raise RPCError(data["error"])
        return data["result"]

    def __getattr__(self, name):
        return lambda *params: self.call(name, *params)
