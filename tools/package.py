#!/usr/bin/env python3
"""Makes the component package (.tcp) of one component of this repository, which an administrator adds in the Ops
Center (Components). The component's folder has its Maven project and package.json, the package definition:

    {"id", "name", "description", "version", "components": [studio names],
     "tck": {"build": ".", "catalog": "<id>.json", "author", "family": palette folder, "tckFamily",
             "components": {"tFileInputParquet": {"name", "icon", "longName", "startable"?, "columns"?, "returns"?}}}}

    package.py <component folder> <Talaxie Studio checkout (tools/fetch-templates.sh)> <output dir>

The package names the Talaxie Studio commit it was made with (talaxie-commit.txt): a Talaxia whose build service uses
another commit refuses it. The Maven build runs the component's tests first.
"""
import json
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tck  # noqa: E402


def main(folder, studio, out_dir):
    folder = os.path.abspath(folder)
    batch = json.load(open(os.path.join(folder, "package.json")))
    t = batch["tck"]
    # the Maven project, relative to the component's folder
    t["build"] = os.path.relpath(os.path.join(folder, t.get("build", ".")), tck.REPO)
    commit = open(os.path.join(tck.REPO, "talaxie-commit.txt")).read().strip()
    files, specs, icons = tck.package_files(studio, batch, HERE)
    missing = [c for c in batch["components"] if c not in specs]
    if missing:
        sys.exit(f"no spec made for {', '.join(missing)}")
    package = {
        "id": batch["id"],
        "name": batch["name"],
        "version": batch["version"],
        "description": batch.get("description", ""),
        "talaxieCommit": commit,
        "components": batch["components"],
        "helpers": [],
        "tck": ["tck/" + t["catalog"]],
    }
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, f"{batch['id']}-{batch['version']}.tcp")
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("package.json", json.dumps(package, indent=2) + "\n")
        for path in sorted(files):
            z.writestr(path, files[path])
        z.writestr("catalog.json", json.dumps(specs, indent=1))
        z.writestr("icons.json", json.dumps(icons))
    libs = sum(1 for f in files if f.startswith("libs/"))
    print(f"{target}: {len(batch['components'])} components, {libs} libraries, {os.path.getsize(target) // 1024} KB")
    return target


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
