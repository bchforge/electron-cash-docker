#!/usr/bin/env python3
r"""Regenerate docs/assets/electron-cash-docker-demo.gif from continuous video.

Prerequisites: a dedicated, already-running mainnet demo Compose stack with a
new, empty disposable wallet (never a funded wallet), Docker
access, Xvfb, xdotool, Google Chrome or Playwright Chromium,
Python Playwright, Pillow,
rapidocr-onnxruntime (read-only UI verification), and a full FFmpeg build with
x11grab, libx264, FFV1 and GIF palette filters. These are developer dependencies only.
Use --browser-executable to select a specific Chrome or Chromium executable.
Install the optional Python tools in a virtual environment outside the repository:
    python3 -m venv ~/.local/share/ecd-demo-venv
    ~/.local/share/ecd-demo-venv/bin/pip install -r requirements-demo.txt
Use an installed Chrome via --browser-executable or install Playwright Chromium.
Native browser and FFmpeg versions are recorded for review.

Prepare a dedicated demo before recording. Copy .env.example to a new file
outside the repository and set a disposable BASIC_AUTH_PASSWORD. Set EC_VERSION
to .env.example's version, NETWORK=mainnet and the documented CashFusion
settings. Assign unique values to ECD_WALLET_VOLUME and ECD_TOR_VOLUME, and
unique tags to ELECTRON_CASH_IMAGE, TOR_IMAGE, CADDY_IMAGE, AUTH_SESSION_IMAGE
and FAIL2BAN_IMAGE. Select free CADDY_HTTP_HOST_PORT and CADDY_HTTPS_HOST_PORT
and a trusted HTTPS URL. Never bypass certificate checks. For example:
    docker compose --env-file ~/.local/state/electron-cash-docker/demo.env -p electron-cash-demo build
    docker compose --env-file ~/.local/state/electron-cash-docker/demo.env -p electron-cash-demo up -d
Create a new empty wallet through the UI before recording. Never record its
seed. After inspection and installation, stop the demo and remove only its own
resources when no longer needed.

Example (from the repository root, with the developer Python environment active):
    python3 scripts/record_demo.py \
      --mode record \
      --url https://demo.example.org/ \
      --env-file ~/.local/state/electron-cash-docker/demo.env \
      --project-name electron-cash-demo \
      --fps 12 --final-hold 1.5 \
      --output docs/assets/electron-cash-docker-demo.gif

After inspecting the candidate and validation PNGs under /tmp/electron-cash-demo:
    python3 scripts/record_demo.py --mode install
Set DEMO_URL or pass --url. Use the same URL/project/output/work-dir arguments
when installing the inspected candidate.

Safety: password is read from env (BASIC_AUTH_PASSWORD or the local env file);
it is never stored or printed. Never start a CashFusion round. After showing the
manual-first defaults, briefly LEFT-click the icon to show green Auto-Fuse on
the verified empty wallet. Disable it again outside the recording, even on error.
Only verified status/settings controls
are clicked. This tool never sends/signs/broadcasts transactions or opens keys,
seeds, or transaction controls. It never starts or changes Docker deployments.
Intermediate video, palette, validation frames, and backup stay under /tmp.
Record mode produces a candidate only; inspect its PNGs, then --mode install
validates the media and installs it. Existing output is backed up before recording.

The approved sequence is login, real HTTPS address directly to password, wallet,
network Overview followed by Tor Proxy, CashFusion menu and settings, then the
active indicator.
The default is 1280x800 at 12 fps, two seconds on the address and network
Overview, 2.5 seconds on Tor, three seconds on settings and 1.5 seconds at the
end. OCR and actual application readiness can add time. Network state, rendering,
timing and encoded bytes can vary. Recording preserves the sequence and checks,
but does not promise identical bytes. Update VERSION and EC_VERSION in .env.example for new versions. Update the
dedicated demo .env and rebuild its images before recording. Record, inspect the
candidate and encoded frames, then install with identical options and inputs.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
from functools import lru_cache
from contextlib import contextmanager
import os
from pathlib import Path
import re
import shutil
import subprocess
import time
from urllib.parse import urlsplit

DEFAULT_ENV = Path.home() / '.local' / 'state' / 'electron-cash-docker' / 'demo.env'
DEFAULT_PROJECT_NAME = 'electron-cash-demo'
WIDTH, HEIGHT = 1280, 800
ROOT = Path(__file__).resolve().parents[1]

OVERLAY = r"""
(() => {
  function install() {
    if (!document.body || document.getElementById('demo-pointer')) return;
    const style = document.createElement('style');
    style.textContent = `
      #demo-pointer {position:fixed;left:70px;top:80px;width:24px;height:30px;
        z-index:2147483647;pointer-events:none;filter:drop-shadow(1px 2px 2px #0008)}
      .demo-ripple {position:fixed;width:22px;height:22px;border:3px solid #e7a400;
        border-radius:50%;z-index:2147483646;pointer-events:none;
        transform:translate(-50%,-50%);animation:demo-click .6s ease-out forwards}
      @keyframes demo-click {to {transform:translate(-50%,-50%) scale(3);opacity:0}}
    `;
    document.head.appendChild(style);
    const pointer=document.createElement('div');pointer.id='demo-pointer';
    pointer.innerHTML='<svg width="24" height="30" viewBox="0 0 24 30">'+
      '<path d="M2 2 L2 23 L8 18 L13 28 L18 25 L13 16 L22 16 Z" '+
      'fill="white" stroke="#182333" stroke-width="1.6"/></svg>';
    document.body.appendChild(pointer);
    window.demoPosition={x:70,y:80};
    window.demoMove=(x,y)=>{window.demoPosition={x,y};pointer.style.left=x+'px';pointer.style.top=y+'px'};
    window.demoClick=(x,y)=>{const r=document.createElement('div');r.className='demo-ripple';
      r.style.left=x+'px';r.style.top=y+'px';document.body.appendChild(r);setTimeout(()=>r.remove(),650)};
  }
  document.addEventListener('DOMContentLoaded',install);install();
})();
"""


def password_from_env(path):
    password = os.environ.get('BASIC_AUTH_PASSWORD')
    if password is None:
        for line in path.read_text().splitlines():
            key, sep, value = line.strip().removeprefix('export ').partition('=')
            if sep and key.strip() == 'BASIC_AUTH_PASSWORD':
                password = value.strip()
                if len(password) > 1 and password[0] == password[-1] and password[0] in "\"'":
                    password = password[1:-1]
                break
    if not password:
        raise RuntimeError('BASIC_AUTH_PASSWORD is missing or empty')
    return password


@lru_cache(maxsize=1)
def ffmpeg_path():
    system = shutil.which('ffmpeg')
    if system:
        return system
    for path in sorted((Path.home() / '.cache/ms-playwright').glob('**/ffmpeg*')):
        if path.is_file() and os.access(path, os.X_OK):
            filters = subprocess.check_output([str(path), '-hide_banner', '-filters'],
                                              text=True, stderr=subprocess.DEVNULL)
            if 'palettegen' in filters and 'paletteuse' in filters:
                return str(path)
            # Playwright's minimal build can record VP8 but often cannot encode GIF.
    try:
        from imageio_ffmpeg import get_ffmpeg_exe
        return get_ffmpeg_exe()
    except ImportError:
        pass
    raise RuntimeError('Install full FFmpeg with x11grab, libx264, FFV1 and GIF palette filters, or use the imageio-ffmpeg dependency in requirements-demo.txt')


def ffmpeg(*args):
    subprocess.run([ffmpeg_path(), '-hide_banner', '-loglevel', 'error', '-y', *map(str, args)], check=True)


def expected_versions(root=ROOT):
    product = (root / 'VERSION').read_text(encoding='utf-8').strip()
    matches = re.findall(r'^EC_VERSION=([^\s#]+)\s*$', (root / '.env.example').read_text(encoding='utf-8'), re.M)
    if not re.fullmatch(r'\d+\.\d+(?:\.\d+)?', product) or len(matches) != 1 or not re.fullmatch(r'\d+\.\d+\.\d+', matches[0]):
        raise ValueError('Invalid or ambiguous product or Electron Cash version')
    return {'product': product, 'electron_cash': matches[0]}


def title_matches(rows, version):
    version_pattern = r'(?<![0-9])' + r'[. ]'.join(map(re.escape, version.split('.'))) + r'(?![0-9])'
    return any('electroncash' in re.sub(r'[^a-z0-9]', '', label.casefold())
               and re.search(version_pattern, label) for label, _ in rows)


def source_identity():
    def git(*args):
        return subprocess.check_output(['git', '-C', str(ROOT), *args], text=True).strip()
    return {'head':git('rev-parse', 'HEAD'), 'dirty':bool(git('status', '--porcelain=v1', '--untracked-files=all')),
            'inputs':{str(path.relative_to(ROOT)):sha256(path) for path in
                      (Path(__file__), ROOT/'VERSION', ROOT/'.env.example', ROOT/'requirements-demo.txt')}}


def require_runtime_versions(product, electron_cash, versions):
    if {'product':product,'electron_cash':electron_cash} != versions:
        raise RuntimeError('Running container versions differ from repository versions')


def settings(args):
    return {'fps':args.fps, 'final_hold':args.final_hold, 'resolution':[WIDTH, HEIGHT]}


def check_candidate_provenance(report, versions, source, capture_settings, actual_runtime):
    for key, actual in (('expected_versions', versions), ('source', source),
                        ('settings', capture_settings), ('runtime', actual_runtime)):
        saved = report.get(key)
        if key == 'source':
            saved = (saved or {}).get('inputs')
            actual = actual.get('inputs')
        if saved != actual:
            raise AssertionError(f'Candidate {key} differs from current values')


def runtime(args, versions):
    """Read only allowlisted runtime fields, never the container's secret env."""
    ids = subprocess.check_output(['docker', 'ps', '--filter',
        f'label=com.docker.compose.project={args.project_name}', '--filter',
        'label=com.docker.compose.service=electron-cash', '--format', '{{.ID}}'], text=True).split()
    if len(ids) != 1:
        raise RuntimeError('Expected exactly one running dedicated Electron Cash container')
    fields = ['NETWORK', 'CASHFUSION_ENABLED', 'CASHFUSION_AUTO_FUSE', 'CASHFUSION_SELECTOR_COUNT']
    values = subprocess.check_output(['docker', 'exec', ids[0], 'printenv', *fields], text=True).splitlines()
    result = dict(zip(fields, values))
    if result != dict(zip(fields, ['mainnet', 'true', 'false', '10'])):
        raise RuntimeError(f'Demo runtime does not match safe mainnet defaults: {result}')
    product = subprocess.check_output(['docker','exec',ids[0],'cat','/etc/electroncash-docker/VERSION'],text=True).strip()
    electron_cash = subprocess.check_output(['docker','exec',ids[0],'/opt/electroncash-venv/bin/python','-c',
        'from electroncash.version import PACKAGE_VERSION; print(PACKAGE_VERSION)'],text=True).strip()
    require_runtime_versions(product, electron_cash, versions)
    result['image_id'] = subprocess.check_output(['docker','inspect','--format','{{.Image}}',ids[0]],text=True).strip()
    if not re.fullmatch(r'sha256:[0-9a-f]{64}', result['image_id']):
        raise RuntimeError('Invalid running image ID')
    return result


def verify_empty_wallet(args):
    """Read only balances/history, never serialize seed or keystore information."""
    code = '''
import json
from electroncash.storage import WalletStorage
from electroncash.wallet import Wallet
path = '/home/electroncash/.electron-cash/wallets/default_wallet'
wallet = Wallet(WalletStorage(path))
balance = list(wallet.get_balance())
coins = len(wallet.get_utxos())
history = sum(bool(v) for v in wallet.storage.get('addr_history', {}).values())
transactions = len(wallet.storage.get('transactions', {}))
assert not any(balance) and not coins and not history and not transactions
print(json.dumps({'balance_satoshis': balance, 'utxos': coins, 'transactions': transactions}))
'''
    result = subprocess.check_output(['docker','exec',
        args.project_name+'-electron-cash-1','/opt/electroncash-venv/bin/python',
        '-c',code],text=True,stderr=subprocess.DEVNULL)
    return json.loads(result.strip().splitlines()[-1])


def move_mouse(page, x, y, seconds=.8):
    start = page.evaluate('window.demoPosition')
    for i in range(1, 33):
        t = i / 32
        t = t*t*(3-2*t)
        px, py = start['x']+(x-start['x'])*t, start['y']+(y-start['y'])*t
        page.mouse.move(px, py)
        page.evaluate('p=>window.demoMove(p.x,p.y)', {'x':px, 'y':py})
        page.wait_for_timeout(seconds*1000/32)


def click_mouse(page, x, y, button='left'):
    move_mouse(page, x, y)
    page.wait_for_timeout(180)
    page.evaluate('p=>window.demoClick(p.x,p.y)', {'x':x, 'y':y})
    page.mouse.down(button=button)
    page.wait_for_timeout(100)
    page.mouse.up(button=button)
    page.wait_for_timeout(650)


def select_browser_address(page, recorded_started, events, field_center):
    """Click the real Chrome address bar and retain cursor positions for encoding."""
    position = page.evaluate('() => ({offsetX: window.screenX, offsetY: window.screenY + window.outerHeight - window.innerHeight, x: window.screenX + window.demoPosition.x, y: window.screenY + window.outerHeight - window.innerHeight + window.demoPosition.y, barX: window.screenX + Math.round(window.outerWidth * .42), barY: window.screenY + Math.round((window.outerHeight-window.innerHeight) * .64)})')
    start = (position['x'], position['y'])
    target = (position['barX'], position['barY'])
    end_at = (position['offsetX'] + field_center[0], position['offsetY'] + field_center[1])
    page.evaluate("document.getElementById('demo-pointer').style.visibility='hidden'")
    gesture = {'stage':'cursor-gesture', 'start':time.monotonic()-recorded_started,
               'from':start, 'to':target, 'end_at':end_at}
    try:
        def travel(origin, destination):
            for i in range(1,33):
                t=i/32
                t=t*t*(3-2*t)
                x=round(origin[0]+(destination[0]-origin[0])*t)
                y=round(origin[1]+(destination[1]-origin[1])*t)
                subprocess.run(['xdotool','mousemove',str(x),str(y)],check=True)
                page.wait_for_timeout(25)
        travel(start,target)
        gesture['arrived'] = time.monotonic()-recorded_started
        subprocess.run(['xdotool','click','1'],check=True)
        subprocess.run(['xdotool','key','--clearmodifiers','Home','shift+End'],check=True)
        events.append({'stage':'01-https-url','seconds':time.monotonic()-recorded_started+0.5})
        page.wait_for_timeout(2000)
        subprocess.run(['xdotool','key','--clearmodifiers','Escape'],check=True)
        gesture['return'] = time.monotonic()-recorded_started
        travel(target,end_at)
        page.evaluate('p => window.demoMove(p.x,p.y)', {'x':field_center[0], 'y':field_center[1]})
        gesture['end'] = time.monotonic()-recorded_started
        return gesture
    finally:
        page.evaluate("document.getElementById('demo-pointer').style.visibility='visible'")


def composite_header_cursor(video, gesture, work_dir):
    """Draw the demonstrated pointer over the real browser capture during the gesture."""
    from PIL import Image, ImageDraw
    image = Image.new('RGBA',(96,120),(0,0,0,0))
    draw = ImageDraw.Draw(image)
    polygon=[(2,2),(2,23),(8,18),(13,28),(18,25),(13,16),(22,16)]
    draw.polygon([(x*4,y*4) for x,y in polygon], fill='white', outline='#182333', width=6)
    cursor = work_dir/'header-cursor.png'
    image.resize((24,30),Image.Resampling.LANCZOS).save(cursor)
    def interpolate(axis):
        a,b,c = gesture['from'][axis],gesture['to'][axis],gesture['end_at'][axis]
        start,arrive,ret,end = (gesture[k] for k in ('start','arrived','return','end'))
        u=f'((t-{start:.6f})/({arrive-start:.6f}))'
        v=f'((t-{ret:.6f})/({end-ret:.6f}))'
        ease=lambda v:f'({v}*{v}*(3-2*{v}))'
        return f'if(lt(t,{arrive:.6f}),{a}+({b}-{a})*{ease(u)},if(lt(t,{ret:.6f}),{b},{b}+({c}-{b})*{ease(v)}))'
    output=work_dir/'pointed.mkv'
    overlay=f"[0:v][1:v]overlay=x='{interpolate(0)}':y='{interpolate(1)}':enable='between(t,{gesture['start']:.6f},{gesture['end']:.6f})':shortest=1:format=auto"
    ffmpeg('-i',video,'-loop','1','-i',cursor,'-filter_complex',overlay,'-c:v','ffv1',output)
    return output


class VerifiedUI:
    """OCR guards canvas controls; unknown UI fails closed before clicking."""
    def __init__(self, page, args):
        from rapidocr_onnxruntime import RapidOCR
        self.ocr = RapidOCR(intra_op_num_threads=2, inter_op_num_threads=2)
        self.page, self.args = page, args
        self.events = []
        self.started = time.monotonic()

    def read(self):
        import numpy as np
        from PIL import Image
        from io import BytesIO
        raw = self.page.screenshot(style='#demo-pointer,.demo-ripple {visibility:hidden!important}')
        source = Image.open(BytesIO(raw)).convert('RGB')
        image = source.resize((source.width * 2, source.height * 2))
        result, _ = self.ocr(np.asarray(image))
        return [(text, [(float(x)/2, float(y)/2) for x,y in box]) for box,text,_ in (result or [])]

    def require(self, text, rows=None):
        rows = rows if rows is not None else self.read()
        normalize = lambda s: re.sub(r'[^a-z0-9]', '', s.casefold())
        found = [(label, box) for label,box in rows if normalize(text) in normalize(label)]
        exact = [(label, box) for label,box in found if normalize(text) == normalize(label)]
        if exact:
            found = exact
        if len(found) != 1:
            raise AssertionError(f'Expected one visible {text!r}, found {len(found)}: {[t for t,_ in rows]}')
        return found[0][1]

    def click_label(self, text, rows=None):
        box = self.require(text, rows)
        click_mouse(self.page, sum(x for x,_ in box)/4, sum(y for _,y in box)/4)

    def stage(self, name, required=()):
        self.stage_started = time.monotonic()
        self.page.screenshot(path=str(self.args.work_dir / (name+'.png')))
        rows = self.read()
        for text in required:
            if not any(re.sub(r'[^a-z0-9]', '', text.casefold()) in
                       re.sub(r'[^a-z0-9]', '', label.casefold()) for label,_ in rows):
                raise AssertionError(f'Missing visible {text!r}: {[t for t,_ in rows]}')
        self.events.append({'stage':name, 'seconds':round(time.monotonic()-self.started,3),
                            'visible_text':[t for t,_ in rows]})
        return rows

    def hold(self, milliseconds):
        remaining = milliseconds - (time.monotonic() - self.stage_started) * 1000
        if remaining > 0:
            self.page.wait_for_timeout(remaining)

    def icon(self, native_x, native_y):
        canvas = self.page.locator('canvas').first
        dimensions = canvas.evaluate('(c)=>({w:c.width,h:c.height})')
        if dimensions != {'w':1600, 'h':900}:
            raise AssertionError('Unknown remote desktop dimensions; refusing icon click')
        box = canvas.bounding_box()
        return box['x']+native_x*box['width']/1600, box['y']+native_y*box['height']/900


def metadata(path):
    from PIL import Image
    with Image.open(path) as image:
        size, count = image.size, image.n_frames
        durations = []
        for i in range(count):
            image.seek(i)
            durations.append(image.info.get('duration',0))
    seconds = sum(durations)/1000
    return {'resolution':list(size), 'frames':count, 'duration':seconds,
            'effective_fps':round(count/seconds,3), 'bytes':path.stat().st_size}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def close_known_dialogs(ui):
    """Restore only verified status/settings windows before recording starts."""
    for _ in range(4):
        rows = ui.read()
        if any('automatichighdpi' in re.sub(r'[^a-z0-9]','',t.casefold()) for t,_ in rows):
            ui.click_label('OK',rows)
        elif any('Auto-Fuse' in t for t,_ in rows):
            ui.page.keyboard.press('Escape')
            ui.page.wait_for_timeout(600)
        elif any('Fusion mode' in t or t == 'Network' for t,_ in rows):
            ui.click_label('Close',rows)
        else:
            return
    raise AssertionError('Could not restore main wallet from known dialogs')


@contextmanager
def recording_display():
    read_fd, write_fd = os.pipe()
    server = subprocess.Popen(['Xvfb', '-displayfd', str(write_fd), '-screen', '0',
                               f'{WIDTH}x{HEIGHT}x24', '-nolisten', 'tcp'], pass_fds=(write_fd,))
    os.close(write_fd)
    previous_display = os.environ.get('DISPLAY')
    try:
        with os.fdopen(read_fd) as pipe:
            number = pipe.readline().strip()
        if not number or server.poll() is not None:
            raise RuntimeError('Xvfb did not start')
        os.environ['DISPLAY'] = ':' + number
        yield
    finally:
        if previous_display is None:
            os.environ.pop('DISPLAY', None)
        else:
            os.environ['DISPLAY'] = previous_display
        server.terminate()
        server.wait(timeout=10)


def record(args):
    from playwright.sync_api import sync_playwright
    versions = expected_versions()
    source = source_identity()
    verified_runtime = runtime(args, versions)
    empty_wallet = verify_empty_wallet(args)
    password = password_from_env(args.env_file)
    if args.output.exists():
        backup = args.work_dir/('before-'+sha256(args.output)[:12]+'.gif')
        if not backup.exists():
            shutil.copy2(args.output, backup)
    with recording_display(), sync_playwright() as pw:
        chrome = args.browser_executable or shutil.which('google-chrome') or shutil.which('google-chrome-stable')
        if chrome and (not Path(chrome).is_file() or not os.access(chrome, os.X_OK)):
            raise RuntimeError('Browser executable is missing or not executable')
        browser = pw.chromium.launch(headless=False, executable_path=chrome,
                                     args=[f'--window-size={WIDTH},{HEIGHT}', '--window-position=0,0'])
        browser_version = browser.version
        # Establish a clean main-wallet starting state outside the final recording.
        setup = browser.new_context(viewport={'width':WIDTH,'height':HEIGHT})
        setup.add_init_script(OVERLAY)
        setup_page = setup.new_page()
        setup_page.goto(args.url,wait_until='networkidle')
        expected_origin = urlsplit(args.url)
        actual_origin = urlsplit(setup_page.url)
        if (actual_origin.scheme, actual_origin.netloc) != (expected_origin.scheme, expected_origin.netloc):
            raise RuntimeError('Demo URL redirected to a different origin')
        setup_page.locator('input[type=password]').fill(password)
        setup_page.get_by_role('button',name='Connect',exact=True).click()
        setup_page.wait_for_url('**/vnc.html**')
        setup_page.goto(args.url.rstrip('/')+'/vnc.html?autoconnect=true&resize=scale')
        setup_page.locator('canvas').first.wait_for(state='visible')
        setup_page.wait_for_timeout(3000)
        ui = VerifiedUI(setup_page,args)
        close_known_dialogs(ui)
        network_x, network_y = ui.icon(1585,881)
        click_mouse(setup_page,network_x,network_y)
        setup_rows = ui.read()
        ui.click_label('Overview',setup_rows)
        overview_rows = ui.stage('setup-overview', ['Connected', 'Blockchain', 'Height'])
        ui.click_label('Close', overview_rows)
        setup.close()
        context = browser.new_context(no_viewport=True)
        context.add_init_script(OVERLAY)
        page = context.new_page()
        capture = None
        active_attempted = False
        try:
            page.goto(args.url, wait_until='networkidle')
            if f"Electron Cash Docker · v{versions['product']}" not in page.locator('body').inner_text():
                raise AssertionError('Login product version differs from repository')
            capture = subprocess.Popen([ffmpeg_path(), '-hide_banner', '-loglevel', 'error', '-y',
                '-f', 'x11grab', '-draw_mouse', '0', '-framerate', str(args.fps), '-video_size', f'{WIDTH}x{HEIGHT}',
                '-i', os.environ['DISPLAY'] + '.0', '-c:v', 'libx264', '-preset', 'ultrafast',
                str(args.work_dir / 'recording.mkv')], stdin=subprocess.PIPE)
            recorded_started = time.monotonic()
            ui.page = page
            ui.events = []
            ui.started = recorded_started
            ui.stage('01-login', ['Electron Cash Docker', 'v'+versions['product']])
            ui.hold(1000)
            field = page.locator('input[type=password]')
            box = field.bounding_box()
            assert box is not None
            field_center = (box['x']+box['width']/2, box['y']+box['height']/2)
            cursor_gesture = select_browser_address(page, recorded_started, ui.events, field_center)
            click_mouse(page, box['x']+box['width']/2,box['y']+box['height']/2)
            for index, char in enumerate(password):
                page.keyboard.type(char, delay=80)
                if index in (1,7):
                    ui.events.append({'stage':f'02-typing-{index}',
                                      'seconds':time.monotonic()-recorded_started})
            del password
            page.wait_for_timeout(500)
            page.screenshot(path=str(args.work_dir/'02-password.png'))
            control = page.get_by_role('button',name='Connect',exact=True)
            box = control.bounding_box()
            assert box is not None
            ui.events.append({'stage':'02-connect','seconds':time.monotonic()-recorded_started+1})
            click_mouse(page,box['x']+box['width']/2,box['y']+box['height']/2)
            page.wait_for_url('**/vnc.html**')
            page.goto(args.url.rstrip('/')+'/vnc.html?autoconnect=true&reconnect=true&resize=scale',
                      wait_until='domcontentloaded')
            page.locator('canvas').first.wait_for(state='visible')
            page.wait_for_timeout(2500)
            title_rows = ui.stage('03-wallet',['CashTokens','History','Balance'])
            if not title_matches(title_rows, versions['electron_cash']):
                raise AssertionError('Electron Cash title version differs from repository')
            ui.hold(500)
            # Hover verifies the actual network status icon before opening it.
            x,y = ui.icon(1585,881)
            move_mouse(page,x,y)
            page.wait_for_timeout(700)
            ui.stage('04-connected',['Network Status','via proxy'])
            click_mouse(page,x,y)
            rows = ui.stage('05-network',['Network','Proxy','Connected','Blockchain','Height'])
            if any('tor-proxy' in label.casefold() for label, _ in rows):
                raise AssertionError('Network Overview expected before Proxy')
            ui.hold(2000)
            ui.click_label('Proxy',rows)
            ui.stage('06-tor',['Use proxy','SOCKS5','tor-proxy','9050'])
            ui.hold(2500)
            ui.click_label('Close')
            ui.stage('07-main',['CashTokens','History','Balance'])
            # Right-click first to show the unchanged manual-first defaults.
            x,y = ui.icon(1462,881)
            move_mouse(page,x,y)
            page.wait_for_timeout(800)
            ui.stage('08-fusion-hover',['CashFusion'])
            click_mouse(page,x,y,button='right')
            rows = ui.stage('09-fusion-click-menu',['Auto-Fuse in Background','Wallet Fusion Settings'])
            # Verify the REAL menu checkbox is empty, in addition to runtime env.
            # Checkbox position is relative to its OCR-verified label, never clicked.
            from PIL import Image
            box = ui.require('Auto-Fuse in Background', rows)
            label_x = min(x for x,_ in box)
            label_y = sum(y for _,y in box)/4
            with Image.open(args.work_dir/'09-fusion-click-menu.png') as menu:
                check = menu.convert('L').crop((round(label_x-14),round(label_y-3),
                                               round(label_x-8),round(label_y+3)))
                if check.getextrema()[0] < 180:
                    raise AssertionError('Auto-Fuse checkbox is not visibly unchecked')
            ui.hold(1200)
            ui.click_label('Wallet Fusion Settings',rows)
            rows = ui.stage('10-fusion-settings',['CashFusion',
                'Custom','Target number of coins in wallet','10','Number of queued fusions'])
            target_box = ui.require('Target number of coins in wallet',rows)
            count_box = ui.require('10',rows)
            if abs(sum(y for _,y in target_box)/4-sum(y for _,y in count_box)/4) > 8:
                raise AssertionError('Visible 10 is not aligned with the target-count control')
            # No settings are edited. Move away so the configuration remains unobscured.
            move_mouse(page,980,620)
            page.screenshot(path=str(args.work_dir/'11-final.png'))
            ui.events.append({'stage':'11-final','seconds':time.monotonic()-recorded_started,
                              'visible_text':[t for t,_ in rows]})
            ui.hold(3000)
            ui.click_label('Close')
            verify_empty_wallet(args)
            x,y = ui.icon(1462,881)
            move_mouse(page,x,y)
            page.wait_for_timeout(800)
            ui.stage('12-before-activation',['Auto-fusion','Disabled'])
            # Only the verified empty disposable wallet may enable Auto-Fuse.
            active_attempted = True
            click_mouse(page,x,y)
            # Qt status tips refresh on re-entry, not merely on a changed icon.
            move_mouse(page,x-45,y-55)
            move_mouse(page,x,y)
            page.wait_for_timeout(1000)
            ui.stage('13-autofuse-active',['CashFusion','Enabled'])
            move_mouse(page,x-45,y-55)
            page.wait_for_timeout(400)
            page.screenshot(path=str(args.work_dir/'14-green-icon.png'))
            with Image.open(args.work_dir/'14-green-icon.png') as active_image:
                icon = active_image.convert('RGB').crop((round(x-11),round(y-11),round(x+11),round(y+11)))
                pixels = icon.load()
                green_pixels = sum(g > r+18 and g > b+8 and g > 100
                    for r,g,b in (pixels[i,j] for i in range(icon.width) for j in range(icon.height)))
                if green_pixels < 12:
                    raise AssertionError('CashFusion icon is not visibly green')
            # Leave the real green icon unobscured by both pointer and tooltip.
            ui.stage('15-final-active',['CashTokens','History','Balance'])
            verify_empty_wallet(args)
            final_started = time.monotonic()
            page.wait_for_timeout(args.final_hold*1000)
            final_elapsed = time.monotonic()-final_started
        finally:
            try:
                if capture is not None and capture.stdin is not None:
                    capture.stdin.write(b'q\n')
                    capture.stdin.flush()
                if capture is not None and capture.wait(timeout=30) != 0:
                    raise RuntimeError('Desktop capture failed')
            finally:
                if capture is not None and capture.poll() is None:
                    capture.terminate()
                    capture.wait(timeout=10)
                context.close()
            # Cleanup is outside the video; always restore Auto-Fuse disabled.
            if active_attempted:
                cleanup = browser.new_context(viewport={'width':WIDTH,'height':HEIGHT})
                cleanup.add_init_script(OVERLAY)
                p = cleanup.new_page()
                p.goto(args.url,wait_until='networkidle')
                p.locator('input[type=password]').fill(password_from_env(args.env_file))
                p.get_by_role('button',name='Connect',exact=True).click()
                p.wait_for_url('**/vnc.html**')
                p.goto(args.url.rstrip('/')+'/vnc.html?autoconnect=true&resize=scale')
                p.locator('canvas').first.wait_for(state='visible')
                p.wait_for_timeout(3000)
                cleanup_ui = VerifiedUI(p,args)
                x,y = cleanup_ui.icon(1462,881)
                move_mouse(p,x,y)
                p.wait_for_timeout(1400)
                rows = cleanup_ui.read()
                if any(('autofusion' in re.sub(r'[^a-z0-9]','',t.casefold())
                        and 'enabled' in t.casefold()) or
                       ('cashfusion' in t.casefold() and 'fusing' in t.casefold()
                        and 'background' in t.casefold()) for t,_ in rows):
                    click_mouse(p,x,y)
                    move_mouse(p,x-45,y-55)
                    move_mouse(p,x,y)
                    p.wait_for_timeout(1300)
                cleanup_ui.stage('cleanup-autofuse-off',['Auto-fusion','Disabled'])
                verify_empty_wallet(args)
                cleanup.close()
            browser.close()
    if source_identity()['inputs'] != source['inputs'] or runtime(args, versions) != verified_runtime:
        raise AssertionError('Source or runtime changed during recording')
    webm, candidate = args.work_dir/'recording.mkv',args.work_dir/'candidate.gif'
    webm = composite_header_cursor(webm, cursor_gesture, args.work_dir)
    palette = args.work_dir/'palette.png'
    # Two-pass palette conversion retains every 12 fps sample, including pointer travel.
    filters = f'fps={args.fps},scale={WIDTH}:-2:flags=lanczos'
    ffmpeg('-i',webm,'-vf',filters+',palettegen=stats_mode=full','-frames:v','1',palette)
    ffmpeg('-i',webm,'-i',palette,'-lavfi',filters+'[v];[v][1:v]paletteuse=dither=bayer:bayer_scale=3',
           '-loop','0',candidate)
    media = metadata(candidate)
    if media['effective_fps'] < args.fps*.95 or media['frames'] < 200:
        raise AssertionError('Candidate is not a dense continuous recording')
    # Extract representative frames from encoded GIF, not just browser screenshots.
    for event in ui.events:
        ffmpeg('-i',candidate,'-ss',event['seconds'],'-frames:v','1',
               args.work_dir/('encoded-'+event['stage']+'.png'))
    packages = {}
    for name in ('playwright','Pillow','rapidocr-onnxruntime','numpy','imageio-ffmpeg'):
        packages[name] = importlib.metadata.version(name)
    tool_versions = {'browser':browser_version, 'python':__import__('platform').python_version(), 'xdotool':subprocess.check_output(['xdotool','--version'],text=True).strip(), 'ffmpeg':subprocess.check_output([ffmpeg_path(),'-version'],text=True).splitlines()[0], 'python_packages':packages}
    report = {'url':args.url,'project':args.project_name,'runtime':verified_runtime,
        'expected_versions':versions,'source':source,'settings':settings(args),'tools':tool_versions,
        'events':ui.events,'cursor_gesture':cursor_gesture,'final_hold':final_elapsed,'media':media,
        'empty_wallet':empty_wallet,'autofuse_green_verified':True,'autofuse_restored_off':True,
        'sha256':sha256(candidate),'no_fusion_or_transaction_actions':True,
        'output_before':sha256(args.output) if args.output.exists() else None}
    (args.work_dir/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(media))
    print(f'Candidate ready: {candidate}. Inspect encoded-*.png and 09-fusion-click-menu.png; '
          'then run the same arguments with --mode install.')


def install(args):
    report = json.loads((args.work_dir/'validation.json').read_text())
    candidate = args.work_dir/'candidate.gif'
    if sha256(candidate) != report['sha256']:
        raise AssertionError('Candidate differs from validated recording')
    if report['project'] != args.project_name or report['url'] != args.url:
        raise AssertionError('Candidate was recorded against another demo')
    if args.output.exists() and sha256(args.output) != report['output_before']:
        raise AssertionError('Output changed after recording; refusing to overwrite')
    check_candidate_provenance(report, expected_versions(), source_identity(), settings(args), runtime(args, expected_versions()))
    shutil.copy2(candidate,args.output)
    print(json.dumps({'installed':str(args.output),**metadata(args.output)}))


def main():
    parser = argparse.ArgumentParser(description=(__doc__ or '').split('\n')[0],
        epilog=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--browser-executable', help='path to Chrome or Chromium executable')
    parser.add_argument('--mode',choices=['record','install'],required=True,
                        help='record candidate; install only after visual validation')
    parser.add_argument('--url',default=os.environ.get('DEMO_URL'),help='HTTPS demo URL (or set DEMO_URL)')
    parser.add_argument('--env-file',type=Path,default=DEFAULT_ENV,
                        help='local password env file; BASIC_AUTH_PASSWORD environment takes precedence')
    parser.add_argument('--project-name',default=DEFAULT_PROJECT_NAME,help='dedicated running Compose project')
    parser.add_argument('--output',type=Path,default=Path('docs/assets/electron-cash-docker-demo.gif'),help='final GIF destination')
    parser.add_argument('--fps',type=int,default=12,help='continuous GIF cadence (10–15 fps)')
    parser.add_argument('--final-hold',type=float,default=1.5,help='final green Auto-Fuse status hold, in seconds (1.5–10)')
    parser.add_argument('--work-dir',type=Path,default=Path('/tmp/electron-cash-demo'),help='intermediate media directory under /tmp')
    args = parser.parse_args()
    if not 10 <= args.fps <= 15 or not 1.5 <= args.final_hold <= 10:
        parser.error('Use 10–15 fps and a 1.5–10 second final hold')
    if not args.url:
        parser.error('--url or DEMO_URL is required')
    url = urlsplit(args.url)
    if url.scheme != 'https' or not url.hostname or url.username or url.password:
        parser.error('Use an HTTPS URL with a host and no embedded credentials')
    if not args.work_dir.resolve().is_relative_to(Path('/tmp')):
        parser.error('--work-dir must stay under /tmp')
    args.work_dir.mkdir(parents=True,exist_ok=True)
    record(args) if args.mode == 'record' else install(args)


if __name__ == '__main__':
    main()
