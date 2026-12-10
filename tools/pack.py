"""Builds dist/sukigotchi.vinywidget from this folder.

A .vinywidget is a ZIP without compression: manifest.json first, then the files the page
loads. Like VinyDesk, it leaves out what starts with a dot and the kinds of files a widget
cannot load (README.md, this script...).

    python tools/pack.py

You can also make it with VinyDesk itself: Studio > Create, choose this folder.
"""

import json
import pathlib
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
# The kinds of files a VinyDesk widget can carry.
KINDS = {
    "html", "htm", "css", "js", "mjs", "json", "txt", "wasm", "png", "jpg", "jpeg", "webp",
    "gif", "svg", "avif", "woff2", "mp3", "m4a", "ogg", "flac", "wav",
}
LEFT_OUT = {"dist", "tools", "art"}


def files():
    for path in sorted(ROOT.rglob("*")):
        inside = path.relative_to(ROOT)
        if not path.is_file() or path.is_symlink():
            continue
        if any(part.startswith(".") for part in inside.parts) or inside.parts[0] in LEFT_OUT:
            continue
        if path.suffix[1:].lower() in KINDS and inside.as_posix() != "manifest.json":
            yield inside.as_posix(), path


def main():
    manifest = (ROOT / "manifest.json").read_bytes()
    json.loads(manifest)
    out = ROOT / "dist" / "sukigotchi.vinywidget"
    out.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_STORED) as package:
        package.writestr("manifest.json", manifest)
        for name, path in files():
            package.write(path, name)
            print(name)
    print(f"{out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
