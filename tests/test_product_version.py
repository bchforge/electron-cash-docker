#!/usr/bin/env python3
"""Require runtime banners to use the image's authoritative product version."""

import re
import importlib.util
import subprocess
import sys
import tempfile
from unittest.mock import patch
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ENTRYPOINT = ROOT / "docker" / "entrypoint.sh"
COMPOSE = ROOT / "docker-compose.yml"
VERSION = ROOT / "VERSION"


def test_runtime_version_is_configured() -> None:
    entrypoint = ENTRYPOINT.read_text(encoding="utf-8")
    compose = COMPOSE.read_text(encoding="utf-8")

    # The startup contract accepts major.minor and major.minor.patch; a release bump is not a failure.
    assert re.fullmatch(r"[0-9]+\.[0-9]+(?:\.[0-9]+)?", VERSION.read_text(encoding="utf-8").strip())
    assert "ECD_VERSION_FILE=/etc/electroncash-docker/VERSION" in entrypoint
    assert "mapfile -t ECD_VERSION_LINES" in entrypoint
    assert 'echo "[*] Starting ${ECD_PRODUCT_VERSION} noVNC wallet"' in entrypoint
    assert 'echo "  Electron Cash Docker v${ECD_PRODUCT_VERSION}"' in entrypoint
    assert "ECD_PRODUCT_VERSION" not in compose
    assert "COPY VERSION /etc/electroncash-docker/VERSION" in (ROOT / "docker/Dockerfile").read_text(encoding="utf-8")
    assert "COPY VERSION /etc/electroncash-docker/VERSION" in (ROOT / "docker/auth-session/Dockerfile").read_text(encoding="utf-8")
    assert not re.search(r'Starting v?[0-9]+\.[0-9]+|Electron Cash Docker v[0-9]+\.[0-9]+', entrypoint)


def test_version_contract() -> None:
    sys.path.insert(0, str(ROOT / "docker"))
    spec = importlib.util.spec_from_file_location("auth_version_contract", ROOT / "docker/auth-session/server.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    entrypoint = ENTRYPOINT.read_text(encoding="utf-8")
    start = entrypoint.index('ECD_VERSION_FILE=/etc/electroncash-docker/VERSION')
    end = entrypoint.index('USE_TOR=', start)
    contract = entrypoint[start:end]

    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "VERSION"
        with patch.object(module, "VERSION_PATHS", (path,)):
            for version in ("1.0", "1.0.1", "12.34.56", "", "v1.0", "1.0-rc", "1..0", "1.0.1.2", "1.\n0", " 1.0"):
                path.write_text(version + "\n", encoding="utf-8")
                valid = version in ("1.0", "1.0.1", "12.34.56")
                try:
                    module._product_version()
                    auth_valid = True
                except RuntimeError:
                    auth_valid = False
                shell = subprocess.run(["bash", "-c", contract.replace("/etc/electroncash-docker/VERSION", str(path))], capture_output=True, check=False)
                assert auth_valid == valid and (shell.returncode == 0) == valid, version
            for data in (b"1.0", b"1.0\r\n"):
                path.write_bytes(data)
                assert module._product_version() == "1.0"
                assert subprocess.run(["bash", "-c", contract.replace("/etc/electroncash-docker/VERSION", str(path))], capture_output=True).returncode == 0
            path.unlink()
            assert subprocess.run(["bash", "-c", contract.replace("/etc/electroncash-docker/VERSION", str(path))], capture_output=True).returncode != 0
            try:
                module._product_version()
            except RuntimeError:
                pass
            else:
                raise AssertionError("missing VERSION accepted")

def main() -> None:
    test_runtime_version_is_configured()
    test_version_contract()
    print("PASS runtime product version banner is authoritative")


if __name__ == "__main__":
    main()
