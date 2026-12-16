# mbproto

Python codec for the Wireless Modbus Bridge protocol.

This checkout pins [wmb-proto 3.0.1](https://github.com/cthings-co/wmb-proto/tree/3.0.1).
The schema is unchanged from 3.0.0. The updated specification clarifies that
v3 devices send periodic readings and sniffer captures as v3 without a request ID.

The default constructor sends wire protocol v1, as used by WMB 3.7 with
wmb-proto 1.0.0. Select v2 or v3 explicitly when the target supports it.

```python
from mbproto.mb_protocol_iface import MBProto

legacy = MBProto()
diagnostics = legacy.create_diagnostics()

codec = MBProto(protocol_version=2)
reset = codec.create_network_reset()
```

Network reset is command 8 with an empty payload. It clears the radio’s operational
network settings, including network keys, node address and role, then restarts the
host to re-enable Open Join with the compatible radio application. The factory
Open Join credential is retained on factory-enrolled WMB radios. Host Modbus,
periodic-job and antenna settings are retained. An ACK means accepted, not
completed. The device leaves its old network; commission it again and use its
new node address. A lost ACK does not prove the reset did not happen.

Commands 1–7 retain their v1 payloads.

For a one-shot exchange on v3 firmware, use `MBProto(protocol_version=3)`.
Call `request_id = codec.new_request_id()` for each exchange and pass it to
`codec.create_modbus_oneshot(frame, request_id=request_id)`. Require the
expected source, version, command and ID on data, exceptions and NACKs. Omitting the argument generates an ID
which can be read from the encoded request.

`create_network_reset()` rejects version 1. See
[the protocol specification](https://github.com/cthings-co/wmb-proto/blob/3.0.1/PROTOCOL.md)
for the wire contract.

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

## 2.0.1 release notes

- The source distribution now includes the corrected wmb-proto 3.0.1
  specification. V3 periodic readings and sniffer captures use version 3
  and omit the request ID. The generated bindings and codec are unchanged.

## 2.0.0 release notes

- The codec uses the offline RTU frame generator in upstream PyModbus 3.16.3 or later in the 3.x series. It replaces the cthingsco-pymodbus dependency.
- `print_decoded_msg()` prints ACK-only and NACK replies as `ack_frame`, including for diagnostics and Modbus commands. Modbus response frames still include the decoded RTU data by default.
- Source builds use grpcio-tools 1.73.1 to generate bindings compatible with the minimum protobuf runtime. On Python versions or platforms without a matching grpcio-tools wheel, installing mbproto from source can require a C/C++ toolchain. The published mbproto wheel already contains the bindings.
