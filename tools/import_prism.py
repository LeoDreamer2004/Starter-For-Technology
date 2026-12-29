"""Import verified CurseForge metadata; never copy a launcher's mods or configuration."""

import argparse
import hashlib
import json
import tomllib
from pathlib import Path

DEST = Path(__file__).resolve().parents[1] / "mods"


def read_entry(path):
    entry = tomllib.loads(path.read_text(encoding="utf-8"))
    filename = entry["filename"]
    if Path(filename).name != filename or not filename.endswith(".jar"):
        raise ValueError(f"{path.name}: invalid filename")
    jar = path.parent.parent / filename
    download = entry["download"]
    with jar.open("rb") as stream:
        digest = hashlib.file_digest(stream, download["hash-format"]).hexdigest()
    if digest != download["hash"]:
        raise ValueError(f"{filename}: hash mismatch, refresh Prism metadata first")

    ids = entry["update"].get("curseforge")
    previous = DEST / path.name
    if not ids and previous.exists():
        # Preserve a manually verified cross-platform mapping only for identical files.
        pinned = tomllib.loads(previous.read_text(encoding="utf-8"))
        if pinned["download"]["hash"] == digest and pinned["filename"] == filename:
            ids = pinned["update"].get("curseforge")
    if not ids:
        raise ValueError(f"{filename}: select and verify a CurseForge file manually")

    return f"""name = {json.dumps(entry["name"], ensure_ascii=False)}
filename = {json.dumps(filename)}
side = {json.dumps(entry.get("side") or "both")}

[download]
hash-format = "{download["hash-format"]}"
hash = "{digest}"
mode = "metadata:curseforge"

[update.curseforge]
file-id = {int(ids["file-id"])}
project-id = {int(ids["project-id"])}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mods", type=Path, help="Prism instance's minecraft/mods directory")
    parser.add_argument("--write", action="store_true", help="write changed metadata after review")
    args = parser.parse_args()
    metadata = sorted((args.mods / ".index").glob("*.pw.toml"))
    if not metadata:
        parser.error("no Prism metadata found")
    updates = {}
    for src in metadata:
        dest = DEST / src.name
        if src.name in {"mcpfabric.pw.toml", "gtceu.pw.toml", "sftcore.pw.toml"}:
            continue
        content = read_entry(src)
        if not dest.exists() or dest.read_text(encoding="utf-8") != content:
            updates[dest] = content
    for dest, content in updates.items():
        print(f"{dest.name} -> {tomllib.loads(content)['filename']}")
        if args.write:
            dest.write_text(content, encoding="utf-8")
    for old in sorted(DEST.glob("*.pw.toml")):
        if old.name != "gtceu.pw.toml" and not (args.mods / ".index" / old.name).exists():
            print(f"Review manually (absent from Prism): {old.name}")
    print(f"{len(updates)} updates" + (" applied" if args.write else " (dry run)"))


if __name__ == "__main__":
    main()
