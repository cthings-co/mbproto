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

For a one-shot exchange on v3 firmware, use `MBProto(protocol_version=3)`.
Call `request_id = codec.new_request_id()` for each exchange and pass it to
`codec.create_modbus_oneshot(frame, request_id=request_id)`. Require the
same ID on data, exceptions and NACKs. Omitting the argument generates an ID
which can be read from the encoded request.

`create_network_reset()` rejects version 1. See
[the schema protocol description](wmb-proto/PROTOCOL.md) for the wire contract.

The package build generates the four Python bindings from the pinned
`wmb-proto` schemas. Wheels contain the bindings and can be installed without
a compiler. Source distributions contain the schemas and build hook, so they
can be built without Git. Pip initializes the submodule for Git URL installs.

For development in a local checkout, initialize the schemas and install in
editable mode. Repeat the install after changing the schemas.

```sh
git submodule update --init wmb-proto
python -m pip install -e .
python -m unittest discover -s tests -v
```

Alternatively, `poetry install` generates the bindings when it installs the
project. After editing a schema, run `poetry run ./scripts/compile_protos.sh`
and `poetry run python -m unittest discover -s tests -v`.
