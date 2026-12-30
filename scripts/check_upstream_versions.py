#!/usr/bin/env python3
"""Report official stable releases and upcoming exception reviews."""
from __future__ import annotations

import datetime as dt
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL = 'https://api.github.com/repos/Electron-Cash/Electron-Cash/releases?per_page=100'
SOURCES = {
    'Electron Cash': ('github', URL),
    'Caddy': ('github', 'https://api.github.com/repos/caddyserver/caddy/releases?per_page=5'),
    'noVNC': ('github', 'https://api.github.com/repos/novnc/noVNC/releases?per_page=100'),
    'Tor': ('tor', 'https://www.torproject.org/download/tor/'),
    'Go': ('go', 'https://go.dev/dl/?mode=json&include=all'),
    'Flipstarter': ('gitlab', 'https://gitlab.com/api/v4/projects/flipstarter%2Fflipstarter-electron-cash/repository/tags?per_page=100'),
}


def version(value: str) -> tuple[int, ...]:
    match = re.fullmatch(r'v?(\d+(?:\.\d+){1,3})', value)
    if not match:
        raise ValueError(f'invalid stable version: {value!r}')
    parts = tuple(int(item) for item in match.group(1).split('.'))
    return parts + (0,) * (4 - len(parts))


def inspect(releases: object, pinned: str, exceptions: object, today: dt.date) -> list[str]:
    if not isinstance(releases, list) or not releases:
        raise ValueError('release response is empty or invalid')
    versions = set()
    for item in releases:
        if not isinstance(item, dict) or not all(k in item for k in ('draft', 'prerelease', 'tag_name')):
            raise ValueError('invalid release entry')
        if not isinstance(item['draft'], bool) or not isinstance(item['prerelease'], bool) or not isinstance(item['tag_name'], str):
            raise ValueError('invalid release fields')
        if item['draft'] or item['prerelease']:
            continue
        try:
            versions.add(version(item['tag_name']))
        except ValueError:
            # Older release tags can carry non-version suffixes.
            continue
    if not versions:
        raise ValueError('no stable release found')
    alerts = []
    newest = max(versions)
    if newest > version(pinned):
        alerts.append('Electron Cash: stable ' + '.'.join(map(str, newest[:3] if newest[3] == 0 else newest)) + ' is newer than ' + pinned + '; review compatibility and verified sources before updating.')
    if not isinstance(exceptions, dict) or not isinstance(exceptions.get('exceptions'), list):
        raise ValueError('invalid security exception policy')
    for entry in exceptions['exceptions']:
        if entry.get('status') != 'active':
            continue
        deadline = dt.date.fromisoformat(entry['review_by'])
        if (deadline - today).days <= 14:
            alerts.append(f"{entry['vulnerability_id']}: exception review due {deadline}; assess impact and request maintainer decision.")
    return list(dict.fromkeys(alerts))


def stable_versions(kind: str, data: object) -> set[tuple[int, ...]]:
    if kind == 'tor':
        if not isinstance(data, str):
            raise ValueError('invalid Tor page')
        tags = re.findall(r'>\s*Tor\s+(\d+\.\d+\.\d+\.\d+)\s*<', data)
    else:
        if not isinstance(data, list) or not data:
            raise ValueError('empty or invalid release response')
        tags = []
        for item in data:
            if not isinstance(item, dict):
                raise ValueError('invalid release entry')
            if kind == 'github':
                if not all(k in item for k in ('draft', 'prerelease', 'tag_name')):
                    raise ValueError('invalid GitHub release')
                if not isinstance(item['draft'], bool) or not isinstance(item['prerelease'], bool) or not isinstance(item['tag_name'], str):
                    raise ValueError('invalid GitHub release fields')
                if item['draft'] or item['prerelease']:
                    continue
                tags.append(item['tag_name'])
            elif kind == 'go':
                if not isinstance(item.get('stable'), bool) or not isinstance(item.get('version'), str):
                    raise ValueError('invalid Go release')
                if item['stable']:
                    tags.append(item['version'].removeprefix('go'))
            elif kind == 'gitlab':
                if not isinstance(item.get('name'), str):
                    raise ValueError('invalid GitLab tag')
                tags.append(item['name'])
            else:
                raise ValueError('unknown source')
    found = set()
    for tag in tags:
        try:
            found.add(version(tag))
        except (ValueError, TypeError):
            continue
    if not found:
        raise ValueError('no stable release found')
    return found


def fetch(kind: str, url: str) -> object:
    failure = None
    for _ in range(2):
        try:
            request = urllib.request.Request(url, headers={'Accept': 'application/json' if kind != 'tor' else 'text/html', 'User-Agent': 'electron-cash-docker-maintenance'})
            with urllib.request.urlopen(request, timeout=12) as response:
                raw = response.read(4 * 1024 * 1024 + 1)
            if len(raw) > 4 * 1024 * 1024:
                raise ValueError('response too large')
            return raw.decode('utf-8') if kind == 'tor' else json.loads(raw)
        except (OSError, urllib.error.URLError) as error:
            failure = error
    raise ValueError(f'official release query failed after retry: {failure}')


def main() -> int:
    failures = []
    try:
        text = (ROOT / '.env.example').read_text(encoding='utf-8')
        env = dict(re.findall(r'^([A-Z_]+)=(.+)$', text, re.M))
        dockerfile = (ROOT / 'docker/caddy/Dockerfile').read_text(encoding='utf-8')
        go = re.search(r'^# Go (\d+\.\d+\.\d+) /', dockerfile, re.M)
        plugins = json.loads((ROOT / 'plugins.json').read_text(encoding='utf-8'))['plugins']
        flip = next(p['version'] for p in plugins if p['package_name'] == 'flipstarter')
        if not go:
            raise ValueError('Go version identity missing')
        pins = {'Electron Cash': env['EC_VERSION'], 'Caddy': env['CADDY_VERSION'],
                'noVNC': env['NOVNC_VERSION'], 'Tor': env['TOR_VERSION'],
                'Go': go.group(1), 'Flipstarter': flip}
        policy = json.loads((ROOT / 'security/vulnerability-exceptions.json').read_text(encoding='utf-8'))
        for alert in inspect([{'tag_name': pins['Electron Cash'], 'draft': False, 'prerelease': False}], pins['Electron Cash'], policy, dt.datetime.now(dt.timezone.utc).date()):
            print(alert)
    except (OSError, ValueError, KeyError, TypeError, StopIteration, json.JSONDecodeError) as error:
        print('Upstream review blocked: invalid or missing local version or exception data.', file=sys.stderr)
        return 1
    for name, (kind, url) in SOURCES.items():
        try:
            newest = max(stable_versions(kind, fetch(kind, url)))
            if newest > version(pins[name]):
                latest = '.'.join(map(str, newest[:3] if newest[3] == 0 else newest))
                print(f'{name}: stable {latest} is newer than {pins[name]}; review compatibility and verified sources before updating.')
        except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
            failures.append(name)
            print(f'Source query {name}: official version check failed; review the workflow log and official source before updating.')
            print(f'Upstream review blocked for {name}: invalid response or official release query failed after retry.', file=sys.stderr)
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
