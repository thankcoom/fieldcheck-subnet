# Optional Bittensor 11 bridge

The [official SDK guide](https://www.bittensor.com/docs/sdk) exposes chain state through Subtensor. The [Python package](https://pypi.org/project/bittensor/11.3.18/) separates chain access from neuron networking. FieldCheck supplies its own local message transport. The node fields follow the [RaoFoundation metagraph model](https://github.com/RaoFoundation/subtensor/blob/main/sdk/python/bittensor/metagraph.py). No legacy Axon or Dendrite import is required.

## Local commands

Use a fresh isolated Python 3.12 environment. The package installation step needs a package index or a preloaded wheel cache. The examples and tests below use local fixtures.

    python -m pip install --only-binary=:all: -r requirements-sdk.txt
    python -B sdk_demo.py
    python -B example_validator.py
    python -B -m unittest -v
    python -B verify.py

Run commands from this folder. With Python 3.12.9 and bittensor 11.3.18 all 66 tests passed. With the system Python 3.10.5 the standard-library path passed 63 tests and skipped the three SDK tests. Both environments reproduce the default artifacts. The validator example works without the SDK.

## Boundaries

- `sdk_demo.py` constructs SDK Metagraph, MetagraphNeuron and Balance objects with local placeholders. The sample number 42 is an arbitrary fixture ID. Do not submit it as a NetUID. The demonstration patches Python socket connection and DNS lookup in the parent, then invokes the bundled local miner. No private key is loaded.
- `transport.sdk_snapshot` selects active records and rejects duplicate UIDs or hotkeys. Active status alone is not proof of a miner role. `read_test_directory` requires a caller-provided synchronous client with network set to test. Its single read is `client.subnets.metagraph(netuid=...)`. Tests use a mock for that read. A disconnected real SDK instance verifies that the method exists. No example calls a live RPC.
- `example_validator.py` sends one UTF-8 JSON frame to the fixed `example_miner.py` process over stdin. The miner returns one frame over stdout. Both use the fieldcheck/1 envelope. Requests are limited to 10–256 rows and 64 KiB. The local miner returns median-based predictions. The validator retains truth and reuses the league scoring function. Peer IDs and row aliases assist routing only.
- A future network transport would need authenticated sessions, endpoint review, response streaming limits, retry policy, replay prevention, and proof that the peer still owns its UID at a pinned block. No remote addresses are dialled. No signing or submission operation exists in these examples. The public [network guide](https://www.bittensor.com/docs/concepts/network) distinguishes test from local networks.

Before a live release, separately obtain approval for testnet resources and deployment, retain testnet evidence, and repeat the evaluation against actual remote peers. Do not present the sample results as deployed behavior.
