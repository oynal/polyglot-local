"""Build one portable Polyglot Local download from a clean Git tree."""

from pathlib import Path
import hashlib
import subprocess
import sys
import tarfile
import tempfile
from urllib.request import urlopen
import zipfile

source = Path(__file__).resolve().parent.parent
version = "0.10.1"
node_version = "22.23.5"
platforms = {
    "macOS-arm64": ("macOS", "darwin", "arm64"),
    "macOS-x64": ("macOS", "darwin", "x64"),
    "Windows-x64": ("Windows", "win", "x64"),
    "Windows-arm64": ("Windows", "win", "arm64"),
}
if len(sys.argv) != 3 or sys.argv[1] not in platforms:
    raise SystemExit(f"Usage: python3 {sys.argv[0]} <{'|'.join(platforms)}> <output-dir>")
out = Path(sys.argv[2]).resolve()
out.mkdir(parents=True, exist_ok=True)
release_url = f"https://nodejs.org/dist/v{node_version}"


def download(name):
    with urlopen(f"{release_url}/{name}", timeout=60) as response:
        return response.read()


mac = """#!/bin/sh
set -eu
cd -P -- "$(dirname -- "$0")"
exec ./runtime/node ./server/server.mjs
"""
windows = r"""@echo off
setlocal
pushd "%~dp0" || exit /b 1
".\runtime\node.exe" ".\server\server.mjs"
set "code=%errorlevel%"
if not "%code%"=="0" pause
popd
exit /b %code%
"""

with tempfile.TemporaryDirectory(prefix="polyglot-package-") as temporary:
    base = Path(temporary)
    project_zip = base / "project.zip"
    subprocess.run(
        ["git", "-C", str(source), "archive", "--format=zip", f"--output={project_zip}", "HEAD",
         "server", "extension", "LICENSE", "PRIVACY.md", "SECURITY.md"],
        check=True,
    )
    platform, distribution, architecture = platforms[sys.argv[1]]
    is_mac = platform == "macOS"
    slug = f"PolyglotLocal-v{version}-{platform}-{architecture}"
    folder = base / slug
    with zipfile.ZipFile(project_zip) as archive:
        assert f'"version": "{version}"'.encode() in archive.read("extension/manifest.json")
        archive.extractall(folder)

    binary_name = "node" if is_mac else "node.exe"
    runtime = folder / "runtime"
    runtime.mkdir(exist_ok=True)
    node_folder = f"node-v{node_version}-{distribution}-{architecture}"
    filename = node_folder + (".tar.gz" if is_mac else ".zip")
    checksums = dict(line.split()[::-1] for line in download("SHASUMS256.txt").decode().splitlines() if line.strip())
    payload = download(filename)
    if hashlib.sha256(payload).hexdigest() != checksums[filename]:
        raise SystemExit(f"Node.js SHA-256 mismatch: {filename}")
    distribution_file = base / filename
    distribution_file.write_bytes(payload)
    if is_mac:
        with tarfile.open(distribution_file) as archive:
            with archive.extractfile(f"{node_folder}/bin/node") as binary_file:
                node = binary_file.read()
            with archive.extractfile(f"{node_folder}/LICENSE") as license_file:
                license_text = license_file.read()
    else:
        with zipfile.ZipFile(distribution_file) as archive:
            node = archive.read(f"{node_folder}/node.exe")
            license_text = archive.read(f"{node_folder}/LICENSE")

    binary = runtime / binary_name
    binary.write_bytes(node)
    binary.chmod(0o755)
    (runtime / "NODE-LICENSE.txt").write_bytes(license_text)

    launcher_name = "Start Polyglot Local.command" if is_mac else "Start Polyglot Local.cmd"
    launcher = folder / launcher_name
    launcher.write_text(mac if is_mac else windows, encoding="ascii", newline="\n" if is_mac else "\r\n")
    launcher.chmod(0o755)
    (folder / "START-HERE.txt").write_text(f"""Polyglot Local v{version} — {platform} {architecture}

1. Extract the entire ZIP and keep this folder together.
2. Double-click {launcher_name}. Leave its window open.
3. In Google Chrome open chrome://extensions/. Enable Developer mode.
   Click Load unpacked and select this folder's extension directory.
4. For GPT or Google Free, enter the local pairing code in settings.
   For GPT, choose Continue with ChatGPT and after authorization,
   choose your models for GPT translation. Google Free needs local pairing
   but no ChatGPT account. Chrome Local requires a supported Chrome
   language model and can run without the companion service.

Use the same extracted path for upgrades, or Chrome can create a second
extension with separate settings. Stop the local service with Ctrl+C.
The companion service listens only on 127.0.0.1:18765.

Includes Node.js v{node_version}. Node.js license: runtime/NODE-LICENSE.txt.
Polyglot Local license: LICENSE. See PRIVACY.md for personal data handling.
Source: https://github.com/oynal/polyglot-local
""", encoding="utf-8")

    with zipfile.ZipFile(out / f"{slug}.zip", "w", zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for file in sorted(folder.rglob("*")):
            if file.is_file():
                archive.write(file, f"{slug}/{file.relative_to(folder).as_posix()}")
