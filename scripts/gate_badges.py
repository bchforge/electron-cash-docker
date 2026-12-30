"""Render gate status badges from finalized validation evidence."""
from datetime import datetime
from html import escape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]

def write_badges(manifest, destination=ROOT / 'docs' / 'badges'):
    head = manifest.get('candidate', {}).get('head', '')
    if not re.fullmatch(r'[0-9a-f]{40}', head):
        raise ValueError('invalid candidate SHA')
    date = datetime.strptime(manifest['finished_at'], '%Y-%m-%dT%H:%M:%SZ').strftime('%Y-%m-%d')
    steps = {step['name']: step.get('status') for step in manifest.get('steps', [])}
    overall = manifest.get('overall_status', 'NOT_RUN')
    if manifest.get('final_identity_error') or manifest.get('candidate', {}).get('dirty'):
        overall = 'UNVERIFIED'
    allowed = {'PASS', 'FAIL', 'BLOCKED', 'NOT_RUN', 'UNVERIFIED'}
    overall = overall if overall in allowed else 'UNVERIFIED'
    totals = manifest.get('totals', {}).get('acceptance_tests', {})
    tests = steps.get('acceptance', 'NOT_RUN')
    if tests == 'PASS' and (not totals.get('total') or totals.get('passed') != totals.get('total') or totals.get('failed') or totals.get('not_run')):
        tests = 'UNVERIFIED'
    statuses = {'release-checks': ('Release checks', overall), 'tests': ('Tests', tests), 'bandit': ('Bandit HIGH/HIGH', steps.get('local-sast', 'NOT_RUN')), 'trivy': ('Trivy source', steps.get('source-scans-and-vulnerability-policy', 'NOT_RUN'))}
    destination.mkdir(parents=True, exist_ok=True)
    for filename, (label, status) in statuses.items():
        if overall == 'UNVERIFIED':
            status = 'UNVERIFIED'
        if status not in allowed:
            status = 'NOT_RUN'
        if filename == 'trivy' and status == 'PASS' and any(item.get('scope') == 'source' and item.get('disposition') == 'PASS_WITH_DOCUMENTED_EXCEPTION' for item in manifest.get('_vulnerability_dispositions', [])):
            status = 'PASS with exceptions'
        value = f'{status} · {date} UTC · {head[:8]}'
        left = max(80, 7 * len(label) + 12)
        right = 7 * len(value) + 12
        width = left + right
        color = '#2c8a42' if status.startswith('PASS') else '#a33' if status == 'FAIL' else '#777'
        title = escape(f'{label} | {value}; tested commit {head}', quote=True)
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="20" role="img" aria-label="{title}">
  <title>{title}</title>
  <rect width="{width}" height="20" rx="3" fill="#555"/>
  <path fill="{color}" d="M{left} 0h{right}v20H{left}z"/>
  <g fill="#fff" font-family="Verdana,sans-serif" font-size="11" text-anchor="middle"><text x="{left/2}" y="14">{escape(label)}</text><text x="{left + right/2}" y="14">{escape(value)}</text></g>
</svg>
'''
        (destination / f'{filename}.svg').write_text(svg, encoding='utf-8')
