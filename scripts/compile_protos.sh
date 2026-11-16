#!/bin/bash
set -euo pipefail

# Run from the repository root using the pinned grpcio-tools environment.
python -m grpc_tools.protoc -I=wmb-proto --python_out=mbproto \
    wmb-proto/mb_protocol.proto \
    wmb-proto/mb_protocol_answers.proto \
    wmb-proto/mb_protocol_commands.proto \
    wmb-proto/mb_protocol_enums.proto

# protoc emits sibling imports; these files live inside the mbproto package.
python - <<'PY'
from pathlib import Path
for path in Path('mbproto').glob('*_pb2.py'):
    text = path.read_text()
    for module in ('enums', 'commands', 'answers'):
        name = f'mb_protocol_{module}_pb2'
        text = text.replace(f'import {name}', f'import mbproto.{name}')
    path.write_text(text)
PY
