#!/usr/bin/env python3
import copy
import sys
import tempfile
from pathlib import Path
from xml.etree import ElementTree
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from gate_badges import write_badges

def main():
    m = {'candidate': {'head': 'a' * 40, 'dirty': False}, 'finished_at': '2026-12-30T00:48:56Z', 'overall_status': 'PASS', 'steps': [{'name': n, 'status': 'PASS'} for n in ('acceptance', 'local-sast', 'source-scans-and-vulnerability-policy')], 'totals': {'acceptance_tests': {'total': 46, 'passed': 46, 'failed': 0, 'not_run': 0}, 'vulnerabilities': {'exceptions': 1}}, '_vulnerability_dispositions': [{'scope': 'source', 'disposition': 'PASS_WITH_DOCUMENTED_EXCEPTION'}]}
    with tempfile.TemporaryDirectory() as d:
        out = Path(d)
        write_badges(m, out)
        for path in out.glob('*.svg'):
            title = ElementTree.parse(path).getroot().find('{http://www.w3.org/2000/svg}title').text
            assert '2026-12-30' in title and 'a' * 40 in title and 'PASS' in title
        assert 'exceptions' in (out / 'trivy.svg').read_text()
        partial = copy.deepcopy(m); partial['totals']['acceptance_tests']['passed'] = 45
        write_badges(partial, out)
        assert 'UNVERIFIED' in (out / 'tests.svg').read_text()
        identity = copy.deepcopy(m); identity['final_identity_error'] = 'mismatch'
        write_badges(identity, out)
        assert 'UNVERIFIED' in (out / 'bandit.svg').read_text()
        for field, value in (('head', 'bad'), ('finished_at', 'invalid')):
            invalid = copy.deepcopy(m)
            if field == 'head': invalid['candidate']['head'] = value
            else: invalid[field] = value
            try: write_badges(invalid, out)
            except ValueError: pass
            else: raise AssertionError('invalid input accepted')
        import ci
        original = ci.write_badges
        try:
            ci.write_badges = lambda manifest: write_badges(manifest, out)
            early = {'candidate': m['candidate'], 'finished_at': m['finished_at'], 'overall_status': 'FAIL', 'report_dir': d}
            ci.finalize_manifest(early)
            assert (out / 'release-checks.svg').exists()
            assert 'FAIL' in (out / 'release-checks.svg').read_text()
            assert 'NOT_RUN' in (out / 'tests.svg').read_text()
            assert (out / 'gate-manifest.sha256').exists()
        finally:
            ci.write_badges = original
        failed = copy.deepcopy(m); failed['overall_status'] = 'BLOCKED'; failed['steps'] = []; failed['totals'] = {}
        write_badges(failed, out)
        assert 'BLOCKED' in (out / 'release-checks.svg').read_text()
        assert 'NOT_RUN' in (out / 'tests.svg').read_text()
        failed['overall_status'] = 'FAIL'; failed['steps'] = [{'name': 'local-sast', 'status': 'FAIL'}]
        write_badges(failed, out)
        assert 'FAIL' in (out / 'bandit.svg').read_text()
        failed['candidate']['dirty'] = True
        write_badges(failed, out)
        assert 'UNVERIFIED' in (out / 'release-checks.svg').read_text()
    print('PASS gate badge rendering')

if __name__ == '__main__': main()
