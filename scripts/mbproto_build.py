"""Build a regular wheel in a writable copy of the source distribution inputs."""
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

from poetry.core.factory import Factory
from poetry.core.masonry import api as poetry
from poetry.core.masonry.builders.sdist import SdistBuilder
from poetry.core.masonry.builders.wheel import WheelBuilder

from generate_bindings import ROOT, check_schemas, generate_bindings


def build_sdist(sdist_directory, config_settings=None):
    check_schemas()
    return poetry.build_sdist(sdist_directory, config_settings)


def _wheel_builder(root, config_settings, metadata_directory=None, *, editable=False):
    project = Factory().create_poetry(root, with_groups=False)
    # Poetry treats a build script as a native extension. This backend generates
    # only Python source and runs the script's generator itself.
    project.package.build_config = {}
    return WheelBuilder(project, editable=editable, config_settings=config_settings,
                        metadata_directory=Path(metadata_directory) if metadata_directory else None)


def prepare_metadata_for_build_wheel(metadata_directory, config_settings=None):
    return _wheel_builder(ROOT, config_settings).prepare_metadata(Path(metadata_directory)).name


prepare_metadata_for_build_editable = prepare_metadata_for_build_wheel


def build_editable(wheel_directory, config_settings=None, metadata_directory=None):
    generate_bindings(ROOT / "mbproto")
    builder = _wheel_builder(ROOT, config_settings, metadata_directory, editable=True)
    return builder.build(Path(wheel_directory)).name


def build_wheel(wheel_directory, config_settings=None, metadata_directory=None):
    check_schemas()
    project = Factory().create_poetry(ROOT, with_groups=False)
    sources = SdistBuilder(project, config_settings=config_settings)
    with TemporaryDirectory() as temporary:
        stage = Path(temporary)
        for source in sources.find_files_to_add(exclude_build=False):
            target = stage / source.relative_to_source_root()
            target.parent.mkdir(parents=True, exist_ok=True)
            copyfile(source.path, target)

        generate_bindings(stage / "mbproto")
        builder = _wheel_builder(stage, config_settings, metadata_directory)
        return builder.build(Path(wheel_directory)).name
