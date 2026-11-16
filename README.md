# mbproto

Python codec for the Wireless Modbus Bridge protocol.

Version 2.0 defaults to wire protocol version 2. For older firmware, select
version 1 explicitly:

```python
from mbproto.mb_protocol_iface import MBProto

legacy = MBProto(protocol_version=1)
diagnostics = legacy.create_diagnostics()

codec = MBProto()  # protocol version 2
reset = codec.create_network_reset()
```

Network reset is command 8 with an empty payload. It clears **all radio
settings**, including keys, radio node address and role, then restarts the host
to re-enable Open Join with the compatible radio application. Host Modbus,
periodic-job and antenna settings are retained. An ACK means accepted, not
completed. The device leaves its old network; commission it again and use its
new node address. A lost ACK does not prove the reset did not happen.

Commands 1–7 retain their payloads and can be encoded with either version.
`create_network_reset()` rejects version 1. See
[the schema protocol description](wmb-proto/PROTOCOL.md) for the wire contract.

Generated Python schemas are included so source/VCS installs work without
running a compiler. The `wmb-proto` submodule is the source of truth. Regenerate
with the pinned generator and run the tests before committing:

```sh
git submodule update --init
poetry install
poetry run ./scripts/compile_protos.sh
poetry run python -m unittest discover -s tests -v
```
