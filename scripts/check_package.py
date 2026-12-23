"""Check release labels, the packed font files and their reproducibility."""
from datetime import date
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

from build_font import FAMILY, POSTSCRIPT, ROOT, package_version


def check_labels(version):
    if os.environ.get("GITHUB_REF_TYPE") == "tag":
        tag = os.environ["GITHUB_REF_NAME"]
        assert tag == f"v{version}", (tag, version)
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    history = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    headings = [line for line in history.splitlines() if line.startswith("## ")]
    assert headings[0] == "## [Unreleased]"
    versions = []
    dates = []
    for heading in headings[1:]:
        entry = re.fullmatch(r"## \[(\d+\.\d+\.\d+)\] - (\d{4}-\d{2}-\d{2})", heading)
        assert entry, heading
        versions.append(tuple(map(int, entry[1].split("."))))
        dates.append(date.fromisoformat(entry[2]))
    assert versions == sorted(set(versions), reverse=True)
    assert dates == sorted(dates, reverse=True)
    assert headings[1].startswith(f"## [{version}] - ")
    assert f"Regular · {version}**" in readme
    assert f"/michroma-jp/v{version}/fonts/{POSTSCRIPT}.ttf" in readme
    for release in versions:
        number = ".".join(map(str, release))
        assert f"[{number}]: https://github.com/johnmorrisdotca/michroma-jp/tree/v{number}" in history
    for link in re.findall(r"\]\(([^)]+)\)", readme):
        if not link.startswith(("https://", "#")):
            assert (ROOT / link).exists(), link


def check_archive(folder, version):
    npm = shutil.which("npm")
    if not npm:
        raise RuntimeError("Install Node.js with npm to verify the packed files.")
    subprocess.run([npm, "pack", "--ignore-scripts", "--silent", "--pack-destination", str(folder)],
                   cwd=ROOT, check=True)
    archive, = folder.glob("*.tgz")
    with tarfile.open(archive) as tar:
        files = {item.name.removeprefix("package/"): tar.extractfile(item).read()
                 for item in tar if item.isfile()}
    package = json.loads(files["package.json"])
    assert package["version"] == version
    assert package["publishConfig"]["access"] == "public" and not package.get("private")
    assert not package.get("dependencies")
    assert not any(name.endswith(".png") for name in files)
    assert archive.stat().st_size < 420_000
    for name in ("metadata.json", "unicode.json"):
        assert files[name] == (ROOT / name).read_bytes()
    for file in ("OFL-Michroma.txt", "OFL-M-PLUS-2.txt", "NOTICE.md", "index.css",
                 "fonts/MicromaJP-Bold.woff2", "fonts/MicromaJP-Bold.ttf",
                 "fonts/MicromaJP-Regular.woff2", "fonts/MicromaJP-Regular.ttf"):
        assert files[file] == (ROOT / file).read_bytes(), file
    assert set(files) == {"package.json", "README.md", *package["files"]}
    assert package["license"] == "OFL-1.1"
    assert package["style"] == "./index.css"
    types = package["types"]
    assert types == "./styles.d.ts" and b"export {};" in files["styles.d.ts"]
    for key in (".", "./index.css", "./400.css", "./700.css"):
        entry = package["exports"][key]
        assert list(entry) == ["types", "default"]
        assert entry["types"] == types
        assert entry["default"] == ("./index.css" if key == "." else key)
    for style in ("Regular", "Bold"):
        for suffix in ("ttf", "woff2"):
            path = f"./fonts/MicromaJP-{style}.{suffix}"
            assert package["exports"][path] == path
    for target in package["exports"].values():
        paths = target.values() if isinstance(target, dict) else (target,)
        for path in paths:
            assert path.removeprefix("./") in files, path
    css = files["index.css"].decode()
    assert f'font-family: "{FAMILY}"' in css
    assert f'url("./fonts/{POSTSCRIPT}.woff2")' in css
    assert 'url("./fonts/MicromaJP-Bold.woff2")' in css and "font-weight: 700;" in css
    single = [files[f"{weight}.css"].decode() for weight in (400, 700)]
    assert "\n".join(single) == css
    for weight, sheet in zip((400, 700), single, strict=True):
        assert f"font-weight: {weight};" in sheet
    assert b"Uchusen Rockets 0.43.0" in files["examples/kaminari.js"]
    assert b"Wakusei Planets 1.5.0" in files["examples/planets.js"]
    for example in ("fleet.html", "fleet.js", "kaminari.js", "planets.js"):
        assert files["examples/" + example] == (ROOT / "examples" / example).read_bytes()
    tester = files["examples/index.html"].decode()
    for path in ("../index.css", "specimen.css", "specimen.js"):
        assert f'"{path}"' in tester
    assert package["main"] == package["style"]
    # Compile against the packed export map in a fresh consumer with no wildcard CSS types.
    consumer = folder / "consumer"
    install = consumer / "node_modules" / package["name"]
    for name, data in files.items():
        dest = install / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    entry = consumer / "styles.ts"
    entry.write_text("".join(f'import "{package["name"]}{suffix}";\n'
                             for suffix in ("", "/index.css", "/400.css", "/700.css")),
                     encoding="utf-8")
    subprocess.run(["node", ROOT / "node_modules/typescript/bin/tsc", "--noEmit",
                    "--module", "esnext", "--moduleResolution", "bundler",
                    "--noUncheckedSideEffectImports", entry], cwd=consumer, check=True)
    example = files["examples/ship.html"].decode()
    assert 'href="../index.css"' in example and f'font-family: "{FAMILY}"' in example


def check_build(folder):
    desktop = folder / f"{POSTSCRIPT}.ttf"
    web = desktop.with_suffix(".woff2")
    subprocess.run([sys.executable, "scripts/build_font.py", "--output", desktop],
                   cwd=ROOT, check=True)
    subprocess.run([sys.executable, "-m", "fontTools.ttLib.woff2", "compress", "-o", web, desktop],
                   cwd=ROOT, check=True)
    bold = folder / "MicromaJP-Bold.ttf"
    subprocess.run([sys.executable, "scripts/build_bold.py", "--output", bold],
                   cwd=ROOT, check=True)
    for file in (desktop, web, bold, bold.with_suffix(".woff2")):
        assert file.read_bytes() == (ROOT / "fonts" / file.name).read_bytes(), file.name


if __name__ == "__main__":
    release = package_version()
    check_labels(release)
    with TemporaryDirectory() as temp:
        check_archive(Path(temp), release)
        check_build(Path(temp))
    print(f"{FAMILY} {release} labels and archive verified. All four files rebuild byte for byte.")
