#!/usr/bin/env python3
"""Keep the runtime dependency authority in the consumed manifest."""

from __future__ import annotations

from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]

EXPECTED = {
    "pyaes": "1.6.1",
    "ecdsa": "0.19.2",
    "requests": "2.34.2",
    "qrcode": "7.4.2",
    "protobuf": "6.33.6",
    "jsonrpclib-pelix": "0.4.0",
    "PySocks": "1.7.1",
    "python-dateutil": "2.8.2",
    "stem": "1.8.2",
    "certifi": "2026.11.20",
    "pathvalidate": "3.2.0",
    "qdarkstyle": "3.2.3",
}


def test_manifest_is_exact_runtime_authority() -> None:
    requirements = {}
    for line in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            name, version = line.split("==", 1)
            assert name not in requirements
            requirements[name] = version
    assert requirements == EXPECTED

    dockerfile = (ROOT / "docker" / "Dockerfile").read_text(encoding="utf-8")
    dockerignore = (ROOT / ".dockerignore").read_text(encoding="utf-8").splitlines()
    assert "!requirements-runtime-lock.txt" in dockerignore
    assert "!requirements-hardware-lock.txt" in dockerignore
    assert "COPY requirements.txt /tmp/requirements.txt" in dockerfile
    assert "--require-hashes --requirement /tmp/requirements-runtime-lock.txt" in dockerfile
    assert "--no-deps --no-build-isolation" in dockerfile and "pip check" in dockerfile
    locked = {}
    for line in (ROOT / "requirements-runtime-lock.txt").read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        name_version, *hashes = line.split()
        name, version = name_version.split("==", 1)
        assert name not in locked and hashes and all(re.fullmatch(r"--hash=sha256:[0-9a-f]{64}", h) for h in hashes)
        locked[name] = version
    assert all(locked.get(name) == version for name, version in EXPECTED.items())
    assert "pyaes==1.6.1" not in dockerfile


def main() -> None:
    test_manifest_is_exact_runtime_authority()
    print("PASS consumed runtime dependency manifest and remediation pin")


if __name__ == "__main__":
    main()
