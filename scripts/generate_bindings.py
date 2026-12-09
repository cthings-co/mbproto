"""Generate the package bindings from the pinned protocol schemas."""
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "wmb-proto"
SCHEMAS = ("mb_protocol.proto", "mb_protocol_answers.proto",
           "mb_protocol_commands.proto", "mb_protocol_enums.proto")


def check_schemas():
    for name in SCHEMAS:
        if not (SCHEMA_DIR / name).is_file():
            raise FileNotFoundError(
                f"Missing wmb-proto/{name}. In a Git checkout, run "
                "'git submodule update --init wmb-proto'."
            )


def generate_bindings(package_dir):
    check_schemas()
    # Finish generating all modules before replacing any editable-install files.
    with TemporaryDirectory(dir=package_dir.parent) as staging:
        subprocess.run(
            [sys.executable, "-m", "grpc_tools.protoc", f"-I{SCHEMA_DIR}",
             f"--python_out={staging}", *(str(SCHEMA_DIR / name) for name in SCHEMAS)],
            check=True,
        )
        for name in SCHEMAS:
            module = Path(staging) / (Path(name).stem + "_pb2.py")
            # The schemas use flat imports, but Python installs the modules in mbproto.
            source = re.sub(r"^import (mb_protocol\w*_pb2) as ", r"import mbproto.\1 as ",
                            module.read_text(encoding="utf-8"), flags=re.MULTILINE)
            module.write_text(source, encoding="utf-8", newline="\n")
        for name in SCHEMAS:
            module = Path(staging) / (Path(name).stem + "_pb2.py")
            module.replace(package_dir / module.name)


if __name__ == "__main__":
    generate_bindings(ROOT / "mbproto")
