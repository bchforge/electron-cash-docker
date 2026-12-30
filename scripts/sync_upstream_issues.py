#!/usr/bin/env python3
"""Maintain one issue per current upstream alert on the canonical repository."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = 'bchforge/electron-cash-docker'
MARKER = '<!-- electron-cash-docker-maintenance-watch -->'
RESOLVED = '<!-- resolved-by-maintenance-watch -->'
TITLE = '[maintenance-watch] '
API = 'https://api.github.com/repos/' + REPOSITORY


def alerts_from_result(returncode: int, stdout: str, stderr: str) -> dict[str, str]:
    result = {}
    for line in stdout.splitlines():
        match = re.match(r'^(Electron Cash|Caddy|noVNC|Tor|Go|Flipstarter): stable ([0-9]+(?:\.[0-9]+){1,3}) is newer than ', line)
        if match:
            key = match.group(1).lower().replace(' ', '-') + '-' + match.group(2).replace('.', '-')
        elif re.match(r'^Source query (Electron Cash|Caddy|noVNC|Tor|Go|Flipstarter): ', line):
            key = 'source-query-' + line.split(':', 1)[0].removeprefix('Source query ').lower().replace(' ', '-')
        else:
            match = re.match(r'^((?:CVE|GO)-\d{4}-\d+): exception review due (\d{4}-\d{2}-\d{2}); ', line)
            if not match:
                raise ValueError('unrecognized upstream alert')
            key = match.group(1).lower() + '-' + match.group(2)

        if key in result:
            raise ValueError('duplicate upstream alert')
        result[key] = line
    if returncode and not any(k.startswith('source-query-') for k in result):
        result['source-query'] = 'The upstream query failed after retry. Check the workflow log and official sources before reviewing updates.'
    return result


def plan(open_issues: list[dict], alerts: dict[str, str], *, close_resolved: bool = True) -> list[tuple[str, int | None, str, str]]:
    found = {}
    for issue in open_issues:
        title = issue.get('title', '')
        if (issue.get('pull_request') is not None or not title.startswith(TITLE) or
            issue.get('user', {}).get('login') != 'github-actions[bot]' or
            MARKER not in (issue.get('body') or '')):
            continue
        key = title[len(TITLE):]
        if not re.fullmatch(r'[a-z0-9-]+', key) or key in found:
            raise ValueError('duplicate or invalid managed issue')
        found[key] = issue
    actions = []
    for key, message in sorted(alerts.items()):
        body = MARKER + '\n\n' + message + '\n'
        issue = found.pop(key, None)
        if issue is None:
            actions.append(('create', None, TITLE + key, body))
        elif issue.get('state', 'open') == 'closed':
            if key.startswith('source-query') or RESOLVED in (issue.get('body') or ''):
                actions.append(('reopen', issue['number'], TITLE + key, body))
        elif issue.get('body') != body:
            actions.append(('update', issue['number'], TITLE + key, body))
    for key, issue in sorted(found.items()):
        if issue.get('state', 'open') == 'closed':
            continue
        if not close_resolved:
            continue
        body = (issue.get('body') or MARKER).rstrip() + '\n\n' + RESOLVED + '\n'
        actions.append(('close', issue['number'], TITLE + key, body))

    return actions


def call(method: str, path: str, token: str, payload: dict | None = None):
    body = json.dumps(payload).encode() if payload is not None else None
    request = urllib.request.Request(API + path, data=body, method=method, headers={
        'Accept': 'application/vnd.github+json', 'Authorization': 'Bearer ' + token,
        'X-GitHub-Api-Version': '2022-11-28', 'User-Agent': 'electron-cash-docker-maintenance'})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def main() -> int:
    if os.environ.get('GITHUB_REPOSITORY') != REPOSITORY or os.environ.get('GITHUB_REF') != 'refs/heads/main' or os.environ.get('GITHUB_EVENT_NAME') not in ('schedule', 'workflow_dispatch'):
        print('Upstream issue reporting is restricted to the canonical main branch.', file=sys.stderr)
        return 1
    token = os.environ.get('GH_TOKEN', '')
    if not token:
        print('Issue reporting unavailable: GH_TOKEN missing.', file=sys.stderr)
        return 1
    try:
        result = subprocess.run([sys.executable, str(ROOT / 'scripts/check_upstream_versions.py')], text=True, capture_output=True, timeout=180, check=False)
        if result.returncode:
            detail = result.stderr.lower()
            if 'invalid' in detail or 'no stable' in detail or 'missing' in detail:
                reason = 'invalid or missing release or exception data'
            elif 'query failed' in detail:
                reason = 'official release query failed after retry'
            else:
                reason = 'release or exception check failed'
            print('Maintenance check failed: ' + reason + '.', file=sys.stderr)
        alerts = alerts_from_result(result.returncode, result.stdout, result.stderr)
        issues = []
        for page in range(1, 21):
            items = call('GET', f'/issues?state=all&per_page=100&page={page}', token)
            if not isinstance(items, list):
                raise ValueError('invalid issue response')
            issues.extend(items)
            if len(items) < 100:
                break
        else:
            raise ValueError('issue list exceeded safe pagination limit')
        for action, number, title, body in plan(issues, alerts, close_resolved=result.returncode == 0):
            if action == 'create':
                call('POST', '/issues', token, {'title': title, 'body': body})
            elif action == 'update':
                call('PATCH', f'/issues/{number}', token, {'body': body})
            elif action == 'reopen':
                call('PATCH', f'/issues/{number}', token, {'state': 'open', 'body': body})
            else:
                call('PATCH', f'/issues/{number}', token, {'state': 'closed', 'body': body})
        return 1 if result.returncode else 0
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired, urllib.error.URLError) as error:
        print('Maintenance reporting failed; check official sources and workflow permissions:', type(error).__name__, file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
