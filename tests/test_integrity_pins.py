#!/usr/bin/env python3
"""Semantic checks for critical upstream identity and integrity tuples."""

from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = ROOT / ".env.example"
EXPECTED_PINS = {
    "EC_VERSION": "4.4.7",
    "EC_COMMIT": "0b63915a14ca06e6a5b4efc48f87d3528a75e7e6",
    "EC_ARCHIVE_SHA256": "2f22773b7f35ad906d42c51cde09445fb49baa25b653e258207cf1cbb8406af5",
    "NOVNC_VERSION": "1.6.0",
    "NOVNC_COMMIT": "a8dfd6a3ea3c74244f5ebdaa5a7f1023007a7820",
    "NOVNC_ARCHIVE_SHA256": "ebb8eabcd3670ce1a02e4025f03976826c289121cf631183647bd8325b003403",
    "TOR_VERSION": "0.4.9.18",
    "TOR_SOURCE_SHA256": "d40321e3b9fadd8783e2c9d1606586592f2c65184b1c6e81d1fbe3fd586cdc59",
}


def parse_env() -> dict[str, str]:
    return {
        key: value
        for key, value in (
            line.split("=", 1)
            for line in ENV_FILE.read_text(encoding="utf-8").splitlines()
            if line and not line.startswith("#") and "=" in line
        )
    }


def validate_tuple(version: str, commit: str, resolver) -> None:
    expected = resolver(version)
    if commit != expected:
        raise AssertionError(f"commit {commit} does not identify release {version}")


def test_positive_upstream_identity() -> None:
    values = parse_env()
    for key, expected in EXPECTED_PINS.items():
        assert values[key] == expected
    assert re.fullmatch(r"[0-9a-f]{40}", values["EC_COMMIT"])
    assert re.fullmatch(r"[0-9a-f]{40}", values["NOVNC_COMMIT"])

    plugin_text = (ROOT / "plugins.json").read_text(encoding="utf-8")
    assert '"version": "1.5"' in plugin_text
    assert "/archive/v1.5.0/" in plugin_text
    assert "flipstarter-electron-cash-v1.5.0" in plugin_text


def test_upstream_identity_matches_recorded_contract() -> None:
    values = parse_env()
    for key, expected in EXPECTED_PINS.items():
        assert values[key] == expected


def test_integrity_metadata_contracts() -> None:
    values = parse_env()
    for key in ("EC_ARCHIVE_SHA256", "NOVNC_ARCHIVE_SHA256", "TOR_SOURCE_SHA256"):
        assert re.fullmatch(r"[0-9a-f]{64}", values[key])
    novnc_dockerfile = (ROOT / "docker/Dockerfile").read_text(encoding="utf-8")
    assert "git submodule sync -- contrib/secp256k1 && \\" in novnc_dockerfile
    assert "git submodule update --init -- contrib/secp256k1 && \\" in novnc_dockerfile
    assert "git submodule update --init --recursive" not in novnc_dockerfile
    assert "GIT_SUBMODULE_SKIP=1 ./contrib/make_secp" in novnc_dockerfile
    assert "https://codeload.github.com/novnc/noVNC/tar.gz/${NOVNC_COMMIT}" in novnc_dockerfile
    assert "https://github.com/novnc/noVNC/archive/" not in novnc_dockerfile
    tor_dockerfile = (ROOT / "docker/tor/Dockerfile").read_text(encoding="utf-8")
    assert "gpgv" in tor_dockerfile
    assert "VALIDSIG" in tor_dockerfile
    assert "does not match the Tor Project checksum file" in tor_dockerfile
    plugin = (ROOT / "plugins.json").read_text(encoding="utf-8")
    assert re.search(r'"archive_sha256": "[0-9a-f]{64}"', plugin)
    assert re.search(r'"sha256": "[0-9a-f]{64}"', plugin)
    caddy = (ROOT / "docker/caddy/Dockerfile").read_text(encoding="utf-8")
    assert "FROM ubuntu:24.04" in caddy
    assert "FROM ubuntu:24.04 AS builder" in caddy
    assert "625e6b3f7170876645a980a9c5813c1bba8b3182ba2d06f002b8dcbb599b9f1f" in caddy
    assert "f9d17b1a3568a74cf5ff519f43de64dd6b90460fb0fc875324b3df8aba991428" in caddy
    assert "https://go.dev/dl/go1.26.12.linux-${TARGETARCH}.tar.gz" in caddy
    assert 'echo "${sha}  /tmp/go.tar.gz" | sha256sum -c -' in caddy
    assert "ARG CADDY_VERSION=2.11.9" in caddy
    assert "ARG CADDY_ARCHIVE_SHA256=fefbe1f72b7a7e244f348c20eba377bb1e6964f51594229d2f38c49eaa2aa9a4" in caddy
    assert "go build -mod=readonly" in caddy and "go mod verify" in caddy
    assert "ENV GOTOOLCHAIN=local CGO_ENABLED=0" in caddy
    assert "grep -q 'CGO_ENABLED=0' /out/build-info" in caddy
    assert "ca-certificates curl" in caddy
    assert "WORKDIR /srv" in caddy and "EXPOSE 80/tcp 443/tcp 443/udp 2019/tcp" in caddy
    assert 'CMD ["caddy", "run", "--config", "/etc/caddy/Caddyfile", "--adapter", "caddyfile"]' in caddy
    fail2ban = (ROOT / "docker/fail2ban/Dockerfile").read_text(encoding="utf-8")
    assert "FROM ubuntu:24.04" in fail2ban


def test_os_packages_follow_lts_repositories() -> None:
    for path in (ROOT / "docker/Dockerfile", ROOT / "docker/caddy/Dockerfile", ROOT / "docker/tor/Dockerfile", ROOT / "docker/auth-session/Dockerfile", ROOT / "docker/fail2ban/Dockerfile"):
        text = path.read_text(encoding="utf-8")
        assert "apt-get update --error-on=any && apt-get upgrade -y --no-install-recommends && apt-get install -y --no-install-recommends" in text
        assert text.count("apt-get update --error-on=any && apt-get upgrade -y --no-install-recommends && apt-get install -y --no-install-recommends") == \
               text.count("apt-get upgrade -y --no-install-recommends")
        assert "--allow-unauthenticated" not in text and "trusted=yes" not in text
        assert "apk add" not in text
        assert "ubuntu:24.04" in text
        for install in re.findall(r"apt-get install -y --no-install-recommends(.*?)(?:&&|\n\s*\n)", text, re.S):
            assert not re.search(r"\b[a-z0-9][a-z0-9+.-]*=[0-9]", install), f"OS revision pin in {path}"


def test_current_os_pins_and_ledger_source() -> None:
    dockerfile = (ROOT / "docker/Dockerfile").read_text(encoding="utf-8")
    tor = (ROOT / "docker/tor/Dockerfile").read_text(encoding="utf-8")
    assert "xvfb" in dockerfile and "curl" in tor
    assert "34f5e0c161c08f65dc0d070ba2ff4c315ed21c4b7e0faa32a46862d0dc1b8f55" in dockerfile
    assert "sha256sum -c -" in dockerfile
    assert "btchip-python-0.1.32.tar.gz" in dockerfile


def main() -> None:
    test_positive_upstream_identity()
    test_upstream_identity_matches_recorded_contract()
    test_integrity_metadata_contracts()
    test_os_packages_follow_lts_repositories()
    test_current_os_pins_and_ledger_source()
    print("PASS semantic upstream identity and integrity metadata checks")


if __name__ == "__main__":
    main()
