"""Create a flat, Data-relative ZIP from a project's explicit runtime manifest."""

import argparse
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


def package(project):
    manifest = json.loads((project / "package.json").read_text(encoding="utf-8"))
    runtime = (project / manifest.get("runtime", "Data")).resolve()
    files = manifest["files"]
    if len({name.casefold() for name in files}) != len(files):
        raise ValueError("Archive paths must be unique")
    entries = {}
    for name in files:
        path = (runtime / name).resolve()
        if not path.is_relative_to(runtime) or path.relative_to(runtime).as_posix() != name:
            raise ValueError(f"Invalid runtime path: {name}")
        if path.suffix.lower() not in {".esp", ".esl", ".pex", ".seq", ".json", ".ini"}:
            raise ValueError(f"Unexpected runtime file type: {name}")
        entries[name] = path.read_bytes()
    entries["README.txt"] = (project / "INSTALL.txt").read_bytes()

    output = project / "dist" / (manifest["archive"] + ".zip")
    output.parent.mkdir(exist_ok=True)
    temporary = output.with_suffix(".tmp")
    try:
        with ZipFile(temporary, "w") as archive:
            for name, contents in sorted(entries.items()):
                archive.writestr(ZipInfo(name), contents, compress_type=ZIP_DEFLATED)
        with ZipFile(temporary) as archive:
            if archive.testzip() is not None or set(archive.namelist()) != set(entries):
                raise ValueError("Package integrity check failed")
        temporary.replace(output)
    finally:
        temporary.unlink(missing_ok=True)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Mod directory containing package.json")
    print(package(parser.parse_args().project.resolve()))
