#!/usr/bin/env python3
"""Deterministic tests for the provider-independent vulnerability policy."""

from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from ci import (  # noqa: E402
    ValidationError,
    PIP_TREE_CHECK,
    enforce_vulnerability_policy,
    load_vulnerability_exceptions,
    pip_vendor_setuptools_proof,
    vulnerability_exception_match,
)


KNOWN = {
    "VulnerabilityID": "CVE-2024-23342",
    "PkgName": "ecdsa",
    "InstalledVersion": "0.19.2",
    "Severity": "HIGH",
    "FixedVersion": "",
}


def test_exact_known_exception_is_accepted() -> None:
    exceptions = load_vulnerability_exceptions(today=dt.date(2026, 12, 22))
    assert vulnerability_exception_match(KNOWN, "source", exceptions) is not None
    with tempfile.TemporaryDirectory(prefix="security-policy-") as temporary:
        report_dir = Path(temporary)
        manifest = {"report_dir": str(report_dir)}
        enforce_vulnerability_policy([("source", [KNOWN])], exceptions, report_dir, manifest)
        report = json.loads((report_dir / "vulnerability-dispositions.json").read_text())
        assert report["overall"] == "PASS"
        assert report["findings"][0]["disposition"] == "PASS_WITH_DOCUMENTED_EXCEPTION"


def test_changed_version_and_scope_do_not_match() -> None:
    exceptions = load_vulnerability_exceptions(today=dt.date(2026, 12, 22))
    changed = dict(KNOWN, InstalledVersion="0.19.0")
    assert vulnerability_exception_match(changed, "source", exceptions) is None
    assert vulnerability_exception_match(KNOWN, "image:tor", exceptions) is None


def test_unknown_no_fix_and_fixable_findings_fail() -> None:
    exceptions = load_vulnerability_exceptions(today=dt.date(2026, 12, 22))
    unknown = dict(KNOWN, VulnerabilityID="CVE-2099-0001")
    fixed = dict(KNOWN, FixedVersion="0.20.0")
    for finding in (unknown, fixed):
        with tempfile.TemporaryDirectory(prefix="security-policy-") as temporary:
            try:
                enforce_vulnerability_policy(
                    [("source", [finding])],
                    exceptions,
                    Path(temporary),
                    {"report_dir": temporary},
                )
            except ValidationError:
                pass
            else:
                raise AssertionError("unsafe vulnerability disposition was accepted")


def test_expired_and_malformed_authority_fails() -> None:
    with tempfile.TemporaryDirectory(prefix="security-policy-") as temporary:
        path = Path(temporary) / "exceptions.json"
        document = json.loads((ROOT / "security/vulnerability-exceptions.json").read_text())
        document["exceptions"][0]["review_by"] = "2026-12-21"
        path.write_text(json.dumps(document), encoding="utf-8")
        try:
            load_vulnerability_exceptions(today=dt.date(2026, 12, 22), path=path)
        except ValidationError:
            pass
        else:
            raise AssertionError("expired exception authority was accepted")

        path.write_text("{}", encoding="utf-8")
        try:
            load_vulnerability_exceptions(today=dt.date(2026, 12, 22), path=path)
        except ValidationError:
            pass
        else:
            raise AssertionError("malformed exception authority was accepted")


def test_pip_vendor_proof_is_narrow_and_fail_closed() -> None:
    digest = "e54426fa4c39020d9d67e7fcbf732a7cb3d54fc6cfa046365a6b2200cca78c9c"
    layer = {"Digest": "sha256:layer", "DiffID": "sha256:diff"}
    pip = {"Name": "pip", "Version": "26.3.1", "Layer": layer,
           "FilePath": "opt/electroncash-venv/lib/python3.12/site-packages/pip-26.3.1.dist-info/METADATA"}
    vendor = {"Name": "setuptools", "Version": "70.3.0", "Layer": layer, "AnalyzedBy": "sbom"}
    doc = {"Metadata": {"ImageID": "sha256:image"}, "Results": [{"Packages": [pip, vendor]}]}
    proof = pip_vendor_setuptools_proof(doc, "sha256:image", digest)
    assert proof.get("verified")
    finding = {"VulnerabilityID": "CVE-2025-47273", "PkgName": "setuptools", "InstalledVersion": "70.3.0",
               "Severity": "HIGH", "FixedVersion": "78.1.1", "Layer": layer}
    with tempfile.TemporaryDirectory(prefix="security-policy-") as temporary:
        path = Path(temporary)
        enforce_vulnerability_policy([("image:electron-cash", [finding])], [], path, {"report_dir": temporary},
                                     {"image:electron-cash": proof})
        for bad, scope, proofs in (
            (dict(finding, Layer={"Digest": "different"}), "image:electron-cash", {"image:electron-cash": proof}),
            (dict(finding, InstalledVersion="70.3.1"), "image:electron-cash", {"image:electron-cash": proof}),
            (dict(finding, VulnerabilityID="CVE-2099-0001"), "image:electron-cash", {"image:electron-cash": proof}),
            (finding, "image:tor", {"image:electron-cash": proof}),
            (finding, "image:tor", {"image:tor": proof}),
            (finding, "image:electron-cash", {}),
        ):
            try:
                enforce_vulnerability_policy([(scope, [bad])], [], path, {"report_dir": temporary}, proofs)
            except ValidationError:
                pass
            else:
                raise AssertionError("unproven HIGH finding was accepted")
    assert not pip_vendor_setuptools_proof(doc, "sha256:image", "altered")
    assert not pip_vendor_setuptools_proof(doc, "sha256:other", digest)
    doc["Results"][0]["Packages"].append(dict(vendor))
    assert not pip_vendor_setuptools_proof(doc, "sha256:image", digest)

    with tempfile.TemporaryDirectory(prefix="security-pip-tree-") as temporary:
        tree = Path(temporary)
        cache = tree / "__pycache__"
        cache.mkdir()
        (tree / "safe.py").write_text("pass\n")
        (cache / "safe.cpython-312.pyc").write_bytes(b"bytecode")
        assert subprocess.run([sys.executable, "-c", PIP_TREE_CHECK, temporary], capture_output=True).returncode == 0
        (cache / "package_index.cpython-312.pyc").write_bytes(b"bytecode")
        assert subprocess.run([sys.executable, "-c", PIP_TREE_CHECK, temporary], capture_output=True).returncode != 0


def main() -> None:
    test_exact_known_exception_is_accepted()
    test_changed_version_and_scope_do_not_match()
    test_unknown_no_fix_and_fixable_findings_fail()
    test_expired_and_malformed_authority_fails()
    test_pip_vendor_proof_is_narrow_and_fail_closed()
    print("PASS machine-enforced vulnerability exception policy")


if __name__ == "__main__":
    main()
