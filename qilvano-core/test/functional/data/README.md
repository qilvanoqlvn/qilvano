# Various test vectors

## mainnet_alt.json

Nonces and expected targets of a 90-block chain on the parameters of Qilvano's main network, with blocks one second
apart so that the difficulty rises. It was built with

```sh
python3 tools/gen_mainnet_alt.py path/to/qilvano-util qilvano-core/test/functional/data/mainnet_alt.json
```

The targets come from the Python model of the difficulty rule, not from the node. They are not blocks of the
real chain.
