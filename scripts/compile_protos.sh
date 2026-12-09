#!/bin/bash
set -euo pipefail

exec python "$(dirname "$0")/generate_bindings.py"
