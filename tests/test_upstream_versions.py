#!/usr/bin/env python3
"""Exercise upstream review decisions without contacting external services."""
import datetime as dt
import importlib.util
import contextlib
import io
from unittest.mock import patch
from pathlib import Path

root = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('upstream', root / 'scripts/check_upstream_versions.py')
assert spec and spec.loader
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_upstream_decisions():
    today = dt.date(2026, 12, 22)
    release = lambda tag, **kw: {'tag_name': tag, 'draft': False, 'prerelease': False, **kw}
    policy = {'exceptions': []}
    assert module.inspect([release('4.4.6'), release('4.4.6.0')], '4.4.6', policy, today) == []
    result = module.inspect([release('4.4.6'), release('4.5.0'), release('4.5.0'), release('5.0', prerelease=True)], '4.4.6', policy, today)
    assert len(result) == 1 and '4.5.0' in result[0]
    result = module.inspect([release('4.4.6')], '4.4.6', {'exceptions': [{'status':'active', 'review_by':'2026-12-31', 'vulnerability_id':'TEST'}]}, today)
    assert len(result) == 1 and 'TEST' in result[0]
    for invalid in ([], {}, [release('invalid')], [{}], [release('4.4.6', draft='false')], [release('4.4.6', prerelease=None)]):
        try:
            module.inspect(invalid, '4.4.6', policy, today)
        except (ValueError, KeyError, TypeError):
            continue
        raise AssertionError('invalid response accepted')


def test_sources_and_partial_failures():
    release = lambda tag, **kw: {'tag_name': tag, 'draft': False, 'prerelease': False, **kw}
    assert max(module.stable_versions('github', [release('v2.0.0'), release('v2.1.0rc1'), release('v3.0.0', prerelease=True)])) == module.version('2.0.0')
    assert max(module.stable_versions('gitlab', [{'name':'v1.5.0'}, {'name':'v1.6.0-rc1'}])) == module.version('1.5.0')
    assert max(module.stable_versions('go', [{'version':'go1.27rc1','stable':False}, {'version':'go1.26.12','stable':True}])) == module.version('1.26.12')
    assert module.stable_versions('tor', '<p>Tor 0.4.9.18</p>') == {module.version('0.4.9.18')}
    for kind, data in [('tor','bad'), ('github',[{}]), ('github',[release('v2.0.0', draft='false')]), ('github',[release('v2.0.0rc1')]), ('go',[{'version':'go1.25'}]), ('gitlab',[])]:
        try:
            module.stable_versions(kind, data)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid official data accepted')
    def fake_fetch(kind, url):
        if 'caddyserver' in url:
            raise ValueError('failure')
        if kind == 'tor':
            return '<p>Tor 0.4.9.19</p>'
        if kind == 'go':
            return [{'version':'go1.26.12','stable':True}]
        if kind == 'gitlab':
            return [{'name':'v1.5.0'}]
        return [release('v4.4.6')] if 'Electron-Cash' in url else [release('v1.6.0')]
    with patch.object(module, 'fetch', side_effect=fake_fetch), contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
        assert module.main() == 1
    assert 'Tor: stable 0.4.9.19' in out.getvalue()
    assert 'Source query Caddy:' in out.getvalue()
    assert 'Caddy' in err.getvalue()


if __name__ == '__main__':
    test_upstream_decisions()
    test_sources_and_partial_failures()
    print('PASS upstream version and exception review checks')
