"""Check the pack sources offline or export one verified CurseForge import ZIP."""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import tomllib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
PRISM_PATCH = Path("patches/net.neoforged.json")


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def toml(path):
    return tomllib.loads(Path(path).read_text(encoding="utf-8"))


def check_prism_patch(versions):
    patch = json.loads(PRISM_PATCH.read_text(encoding="utf-8"))
    require(
        patch["uid"] == PRISM_PATCH.stem and PRISM_PATCH.resolve() == ROOT / PRISM_PATCH,
        "Invalid Prism patch",
    )
    require(
        patch["version"] == versions["neoforge"], "Refresh the Prism patch for this NeoForge version"
    )
    require(
        {"uid": "net.minecraft", "equals": versions["minecraft"]} in patch["requires"],
        "Prism patch targets a different Minecraft version",
    )

    # Prism uses both the launch classpath and the installer's Maven files.
    def mixin(section):
        entries = [
            lib for lib in patch[section] if lib["name"].startswith("net.fabricmc:sponge-mixin:")
        ]
        require(len(entries) == 1, f"Expected exactly one Mixin entry in {section}")
        return entries[0]

    entry = mixin("libraries")
    require(entry == mixin("mavenFiles"), "Prism's Mixin records disagree")
    version = "0.16.5+mixin.0.8.7"
    path = f"net/fabricmc/sponge-mixin/{version}/sponge-mixin-{version}.jar"
    artifact = entry["downloads"]["artifact"]
    require(
        entry["name"] == f"net.fabricmc:sponge-mixin:{version}"
        and artifact["path"] == path
        and artifact["url"] == f"https://maven.fabricmc.net/{path}",
        "Wrong Mixin dependency in the Prism patch",
    )


def check_sources(pack):
    index = toml("index.toml")
    files = {entry["file"]: entry for entry in index["files"]}
    sources = {"options.txt", "CREDITS.md"}
    for folder in ("config", "mods", "resourcepacks", "licenses"):
        sources.update(p.as_posix() for p in Path(folder).rglob("*") if p.is_file())
    require(sources == files.keys(), f"Run packwiz refresh; mismatched files: {sources ^ files.keys()}")
    require(len(files) == len(index["files"]), "Duplicate index entries")

    ignored = subprocess.run(
        ["git", "check-ignore", "--no-index", "--stdin"],
        input="\n".join(sources) + "\n",
        text=True,
        capture_output=True,
        check=False,
    )
    require(ignored.returncode == 1, f"Excluded pack files:\n{ignored.stdout}{ignored.stderr}")

    # Compare the existing packwiz index, without changing the checkout.
    for name, entry in [("index.toml", pack["index"]), *files.items()]:
        path = Path(name)
        require(path.resolve() == ROOT / path, f"Unexpected link: {path}")
        with path.open("rb") as f:
            digest = hashlib.file_digest(f, entry.get("hash-format", index["hash-format"]))
        require(digest.hexdigest() == entry["hash"], f"Run packwiz refresh: {name} has changed")

    options = dict(line.split(":", 1) for line in Path("options.txt").read_text().splitlines())
    require(
        options.keys() == {"lang", "resourcePacks", "incompatibleResourcePacks"},
        "Unexpected personal settings",
    )
    for name in json.loads(options["resourcePacks"]):
        if name.startswith("file/"):
            require("resourcepacks/" + name[5:] in files, f"Missing active pack: {name}")
    for path in Path("resourcepacks").glob("*.zip"):
        with ZipFile(path) as archive:
            require(
                "pack" in json.loads(archive.read("pack.mcmeta")) and not archive.testzip(),
                f"Invalid pack: {path}",
            )

    quests = Path("config/ftbquests/quests")
    chapters = list((quests / "chapters").glob("*.snbt"))
    require(chapters, "No FTB Quests chapters")
    lang = (quests / "lang/zh_cn.snbt").read_text(encoding="utf-8")
    for chapter in chapters:
        match = re.search(r'^\tid: "([\dA-F]{16})"', chapter.read_text(encoding="utf-8"), re.MULTILINE)
        require(
            match and f"chapter.{match[1]}.title:" in lang, f"Missing chapter ID or title: {chapter}"
        )
    print(f"Checked {len(chapters)} chapters and {len(files)} pack files.")
    return files


def check_mods(files):
    projects, jars, names = {}, {}, set()
    local = list(Path("mods").glob("*.jar"))
    require(len(local) == 1 and local[0].match("sftcore-*.jar"), "Expected one local SFTCore JAR")
    with ZipFile(local[0]) as jar:
        require(
            "META-INF/neoforge.mods.toml" in jar.namelist() and not jar.testzip(), "Invalid SFTCore JAR"
        )

    for path in sorted(Path("mods").glob("*.pw.toml")):
        mod = toml(path)
        filename = mod["filename"]
        require(files[path.as_posix()].get("metafile"), f"Not indexed as metadata: {path}")
        require(
            filename == Path(filename).name and filename.endswith(".jar"), f"Invalid filename: {path}"
        )
        require(
            filename not in names and not filename.lower().startswith("mcpfabric"),
            f"Unexpected mod: {filename}",
        )
        names.add(filename)
        cf = mod.get("update", {}).get("curseforge")
        if cf:
            project, file = cf["project-id"], cf["file-id"]
            require(
                project > 0 and file > 0 and project not in projects,
                f"Invalid or duplicate project: {path}",
            )
            projects[project] = file
        else:
            download = mod["download"]
            require(
                download["url"].startswith("https://maven.gtceu.com/"),
                f"Review external download: {path}",
            )
            jars[f"mods/{filename}"] = download
    require(projects and len(jars) == 1 and Path("mods/gtceu.pw.toml").exists(), "Missing mod metadata")
    print(f"Checked {len(projects)} CurseForge entries, GTCEu and SFTCore.")
    return projects, jars


def inspect_zip(output, versions, version, projects, files, jars):
    overrides = {name: entry for name, entry in files.items() if not entry.get("metafile")}
    overrides.update(jars)
    with ZipFile(output) as archive:
        manifest = json.loads(archive.read("manifest.json"))
        require(
            manifest["version"] == version and manifest["overrides"] == "overrides", "Wrong manifest"
        )
        require(manifest["minecraft"]["version"] == versions["minecraft"], "Wrong Minecraft version")
        require(
            manifest["minecraft"]["modLoaders"]
            == [{"id": "neoforge-" + versions["neoforge"], "primary": True}],
            "Wrong loader",
        )
        mods = manifest["files"]
        actual = {mod["projectID"]: mod["fileID"] for mod in mods if mod["required"]}
        require(actual == projects and len(mods) == len(projects), "Wrong CurseForge file list")
        require(archive.read(PRISM_PATCH.as_posix()) == PRISM_PATCH.read_bytes(), "Wrong Prism patch")
        expected = {"manifest.json", "modlist.html", PRISM_PATCH.as_posix()}
        expected.update("overrides/" + name for name in overrides)
        paths = [entry.filename for entry in archive.infolist() if not entry.is_dir()]
        require(
            set(paths) == expected and len(paths) == len(expected),
            "Missing, unexpected or duplicate files",
        )
        for name, entry in overrides.items():
            with archive.open("overrides/" + name) as stream:
                digest = hashlib.file_digest(stream, entry.get("hash-format", "sha256"))
            require(digest.hexdigest() == entry["hash"], f"Unexpected ZIP content: {name}")


def build(version, pack, files, projects, jars):
    require(re.fullmatch(r"[0-9][0-9A-Za-z.+-]*", version), "Invalid version")
    output = Path("dist") / f"Starter-For-Technology-{version}.zip"
    output.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        # Packwiz refreshes the index on export. Never edit the working tree or
        # let a local launcher file outside the index slip into a release.
        stage = Path(tmp) / "pack"
        for name in [*files, "index.toml"]:
            (stage / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(name, stage / name)
        source = Path("pack.toml").read_text(encoding="utf-8")
        (stage / "pack.toml").write_text(
            re.sub(r'^version = ".*"$', f'version = "{version}"', source, count=1, flags=re.MULTILINE),
            encoding="utf-8",
        )
        zipped = Path(tmp) / output.name
        subprocess.run(
            ["packwiz", "curseforge", "export", "--side", "both", "-y", "-o", zipped],
            cwd=stage,
            check=True,
        )
        # Prism keeps the archive root as the instance root; overrides/ becomes minecraft/.
        with ZipFile(zipped, "a", compression=ZIP_DEFLATED) as archive:
            archive.write(PRISM_PATCH, PRISM_PATCH.as_posix())
        inspect_zip(zipped, pack["versions"], version, projects, files, jars)
        shutil.move(zipped, output)
    print(f"Ready: {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check")
    commands.add_parser("build").add_argument("version", nargs="?")
    args = parser.parse_args()
    os.chdir(ROOT)
    pack = toml("pack.toml")
    check_prism_patch(pack["versions"])
    files = check_sources(pack)
    projects, jars = check_mods(files)
    if args.command == "build":
        build(args.version or pack["version"], pack, files, projects, jars)


if __name__ == "__main__":
    main()
