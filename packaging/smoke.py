"""Extract a portable ZIP and check its actual launcher on this OS."""

from pathlib import Path
import os
import subprocess
import sys
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.request import urlopen
import zipfile

package = Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory(prefix="Polyglot smoke ") as temporary:
    parent = Path(temporary)
    with zipfile.ZipFile(package) as archive:
        archive.extractall(parent)
    folder = parent / package.stem
    if os.name == "nt":
        command = ["cmd.exe", "/d", "/c", "call", "Start Polyglot Local.cmd"]
    else:
        launcher = folder / "Start Polyglot Local.command"
        launcher.chmod(0o755)
        (folder / "runtime/node").chmod(0o755)
        command = [str(launcher)]

    with subprocess.Popen(command, cwd=folder, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as process:
        try:
            deadline = time.monotonic() + 25
            while True:
                if process.poll() is not None:
                    raise RuntimeError(f"Launcher exited with {process.returncode}")
                try:
                    with urlopen("http://127.0.0.1:18765/", timeout=1) as response:
                        assert response.status == 200 and b"Polyglot Local V10" in response.read()
                    break
                except URLError:
                    if time.monotonic() >= deadline:
                        raise
                    time.sleep(0.25)
            try:
                urlopen("http://127.0.0.1:18765/status", timeout=2).close()
            except HTTPError as error:
                assert error.code == 401
            else:
                raise RuntimeError("Unauthenticated status request was accepted")
            print(f"{package.name}: launcher, loopback health and pairing check passed")
        finally:
            if os.name == "nt" and process.poll() is None:
                subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], check=False, capture_output=True)
            if process.poll() is None:
                process.kill()
            process.wait(timeout=10)
