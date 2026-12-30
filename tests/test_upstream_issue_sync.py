#!/usr/bin/env python3
"""Exercise alert deduplication and failure handling without GitHub writes."""
import importlib.util
import contextlib
import io
import os
import subprocess
from pathlib import Path
from unittest.mock import patch

root = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('upstream_sync', root / 'scripts/sync_upstream_issues.py')
assert spec and spec.loader
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def issue(key, number, body=None):
    return {'title': module.TITLE + key, 'number': number,
            'user': {'login': 'github-actions[bot]'},
            'body': body or module.MARKER + '\n\nold\n'}


def test_issue_planning():
    assert module.alerts_from_result(0, '', '') == {}
    alerts = module.alerts_from_result(0, 'Electron Cash: stable 4.4.6.1 is newer than 4.4.6; review.\nCVE-2024-23342: exception review due 2026-12-31; review.\n', '')
    assert set(alerts) == {'electron-cash-4-4-6-1', 'cve-2024-23342-2026-12-31'}
    key = 'electron-cash-4-4-6-1'
    body = module.MARKER + '\n\n' + alerts[key] + '\n'
    current = [issue(key, 1, body), issue('cve-2024-23342-2026-12-31', 2)]
    actions = module.plan(current, alerts)
    assert len(actions) == 1 and actions[0][:2] == ('update', 2)
    assert module.plan([issue(key, 1, body)], {key: alerts[key]}) == []
    closed = module.plan(current, {})
    assert closed[0][0] == 'close' and module.RESOLVED in closed[0][3]
    newer = module.alerts_from_result(0, 'Electron Cash: stable 4.4.7 is newer than 4.4.6; review.\n', '')
    assert {x[0] for x in module.plan(current, newer)} == {'create', 'close'}
    human_closed = issue(key, 3, body); human_closed['state'] = 'closed'
    assert module.plan([human_closed], {key: alerts[key]}) == []
    auto_closed = issue(key, 4, body + module.RESOLVED); auto_closed['state'] = 'closed'
    assert module.plan([auto_closed], {key: alerts[key]})[0][0] == 'reopen'
    stale_error = issue('source-query-caddy', 9)
    assert module.plan([stale_error], {'source-query': 'local error'}, close_resolved=False) == [('create', None, module.TITLE+'source-query', module.MARKER+'\n\nlocal error\n')]
    assert module.plan([stale_error], {'source-query-tor': 'tor failed'}, close_resolved=False) == [('create', None, module.TITLE+'source-query-tor', module.MARKER+'\n\ntor failed\n')]
    assert module.plan([stale_error], {}, close_resolved=True)[0][0] == 'close'
    failed_closed = issue('source-query', 5); failed_closed['state'] = 'closed'
    assert module.plan([failed_closed], {'source-query': 'failed'})[0][0] == 'reopen'
    partial = module.alerts_from_result(1, 'Tor: stable 0.4.9.19 is newer than 0.4.9.18; review.\nSource query Caddy: failed.\n', 'network failed')
    assert set(partial) == {'tor-0-4-9-19', 'source-query-caddy'}
    assert module.plan([issue('source-query-caddy', 8)], partial, close_resolved=False)[0][0] == 'update'
    failed = module.alerts_from_result(1, '', 'network failed')
    assert list(failed) == ['source-query']
    assert module.plan(current, failed, close_resolved=False) == [('create', None, module.TITLE+'source-query', module.MARKER+'\n\n'+failed['source-query']+'\n')]
    unrelated = issue('other', 3); unrelated['user']['login'] = 'someone'
    assert module.plan([unrelated], {}) == []
    try:
        module.plan([issue(key, 1), issue(key, 2)], {})
    except ValueError:
        pass
    else:
        raise AssertionError('duplicate managed issues accepted')
    try:
        module.alerts_from_result(0, 'invalid response', '')
    except ValueError:
        pass
    else:
        raise AssertionError('invalid alert accepted')


def test_workflow_guard_and_permissions():
    workflow = (root / '.github/workflows/upstream-watch.yml').read_text(encoding='utf-8')
    assert "github.repository == 'bchforge/electron-cash-docker'" in workflow
    assert "github.ref == 'refs/heads/main'" in workflow
    assert "github.event_name == 'schedule' || github.event_name == 'workflow_dispatch'" in workflow
    assert 'pull_request_target' not in workflow
    assert 'issues: write' in workflow and 'contents: read' in workflow
    assert 'group: upstream-review' in workflow and 'cancel-in-progress: false' in workflow
    assert 'if: failure()' in workflow and 'GITHUB_STEP_SUMMARY' in workflow


def test_repository_event_guards():
    valid = {'GITHUB_REPOSITORY': module.REPOSITORY, 'GITHUB_REF': 'refs/heads/main',
             'GITHUB_EVENT_NAME': 'schedule', 'GH_TOKEN': 'synthetic-only'}
    for key, value in (('GITHUB_REPOSITORY', 'example/private-copy'),
                       ('GITHUB_REPOSITORY', 'other/fork'),
                       ('GITHUB_EVENT_NAME', 'pull_request'),
                       ('GITHUB_REF', 'refs/heads/feature')):
        env = dict(valid); env[key] = value
        with patch.dict(os.environ, env, clear=True), patch.object(module, 'call') as call, patch.object(module.subprocess, 'run') as run:
            assert module.main() == 1
            call.assert_not_called(); run.assert_not_called()
    failed = subprocess.CompletedProcess([], 1, stdout='', stderr='Upstream review blocked: official release query failed after retry: secret-detail')
    previous = issue('electron-cash-4-4-6-1', 42)
    with patch.dict(os.environ, valid, clear=True), patch.object(module, 'call', side_effect=[[previous], {}]) as call, patch.object(module.subprocess, 'run', return_value=failed), contextlib.redirect_stderr(io.StringIO()) as error:
        assert module.main() == 1
        assert 'official release query failed after retry' in error.getvalue()
        assert 'secret-detail' not in error.getvalue()
        assert call.call_count == 2 and call.call_args.args[0] == 'POST'
    for event in ('schedule', 'workflow_dispatch'):
        env = dict(valid); env['GITHUB_EVENT_NAME'] = event
        result = subprocess.CompletedProcess([], 0, stdout='', stderr='')
        with patch.dict(os.environ, env, clear=True), patch.object(module, 'call', return_value=[]) as call, patch.object(module.subprocess, 'run', return_value=result):
            assert module.main() == 0
            assert call.call_count == 1 and call.call_args.args[0] == 'GET'


if __name__ == '__main__':
    test_issue_planning()
    test_workflow_guard_and_permissions()
    test_repository_event_guards()
    print('PASS upstream issue deduplication, event guards and failure checks')
