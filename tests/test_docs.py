#!/usr/bin/env python3
"""Check translated documentation, executable examples and local file links."""
import re
import hashlib
import subprocess
import json
import os
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def main():
    suffixes=('', '-ES', '-ZH-CN', '-DE', '-FR', '-JA', '-PT-BR', '-ZH-TW')
    families=('README', 'docs/USER-GUIDE')
    documents=[]
    for family in families:
        paths=[ROOT / f'{family}{suffix}.md' for suffix in suffixes]
        texts=[path.read_text(encoding='utf-8') for path in paths]
        digest=hashlib.sha256(paths[0].read_bytes()).hexdigest()
        for path, text in zip(paths[1:], texts[1:]):
            marker=re.search(r'<!-- English source SHA-256: ([0-9a-f]{64}) -->', text)
            assert marker and marker.group(1)==digest, f'{path}: stale English source hash'
        selector_labels=None
        for index, (path, text) in enumerate(zip(paths, texts)):
            assert re.findall(r'^(#{1,6})\s+',text,re.M)==re.findall(r'^(#{1,6})\s+',texts[0],re.M), f'{path}: heading structure differs'
            assert re.findall(r'^>\s*\[!(\w+)\]',text,re.M)==re.findall(r'^>\s*\[!(\w+)\]',texts[0],re.M), f'{path}: alerts differ'
            for language in ('bash','powershell'):
                pattern=r'```'+language+r'\n(.*?)```'
                assert re.findall(pattern,text,re.S)==re.findall(pattern,texts[0],re.S), f'{path}: {language} examples differ'
            if family == 'README':
                selectors=re.findall(r'<p\s+align="center"><sub>(.*?)</sub></p>',text,re.S)
                assert len(selectors)==1, f'{path}: expected one language selector'
                selector=selectors[0]
                assert len(re.findall(r'<strong>.*?</strong>',selector,re.S))==1, f'{path}: expected current language in strong'
                links=re.findall(r'<a\s+href="([^"]+)">.*?</a>',selector,re.S)
                expected=[other.name for n,other in enumerate(paths) if n!=index]
                assert links==expected, f'{path}: language selector links differ'
                entries=re.findall(r'<(?:strong|a\s+href="[^"]+")>(.*?)</(?:strong|a)>',selector,re.S)
                assert len(entries)==len(paths), f'{path}: language selector entries differ'
                if selector_labels is None: selector_labels=entries
                assert entries==selector_labels and re.search(r'<strong>'+re.escape(entries[index])+r'</strong>',selector), f'{path}: incorrect current language'
        documents.extend(paths)
    security=(ROOT/'SECURITY.md').read_text()
    assert not (ROOT/'docs/release-security.md').exists(), 'retired release document recreated'
    assert not re.search(r'^#{1,6}\s+.*Caddy',security,re.M), 'retired Caddy section recreated'
    for token in ('FETCHED_NOT_ASSESSED','security/upstream-reviews.json',
                  'security-attestation.json','--evaluation','SECURITY_ATTESTATION',
                  'outside Git','no commit','requires real analysis'):
        assert token in security, 'missing external review documentation: '+token
    en=(ROOT/'docs/USER-GUIDE.md').read_text()
    es=(ROOT/'docs/USER-GUIDE-ES.md').read_text()
    blocks=lambda text:re.findall(r'```bash\n(.*?)```',text,re.S)
    assert blocks(en)==blocks(es), 'EN/ES executable examples differ'
    assert re.findall(r'```powershell\n(.*?)```',en,re.S)==re.findall(r'```powershell\n(.*?)```',es,re.S)
    required=('EC_LANGUAGE=en_US','EC_LANGUAGE=','NETWORK=mainnet','CASHFUSION_ENABLED=true',
              'CASHFUSION_AUTO_FUSE=false','CADDY_EDGE_BIND=127.0.0.1','CADDY_TLS_MODE=auto',
              'JSONRPC_HOST_PORT','HW_USB_GID','COMPOSE_FILE','BACKUP_DIR','stat -c')
    for token in required:
        assert token in en and token in es, token
    language_contracts=(
        (en, ('starts in English by default', 'new configuration',
              'any locale supported', 'All 38 official EC 4.4.7 locale codes are supported',
              'an empty value (`EC_LANGUAGE=`) selects System',
              'keep their saved Settings choice', 'changes survive restarts',
              'the ECD login reflects them on reload without restarting the container',
              'the README and user guide are available in eight languages')),
        (es, ('se inicia en inglés por defecto', 'configuración nueva',
              'cualquier código de idioma admitido', 'Se admiten los 38 códigos oficiales de EC 4.4.7',
              'un valor vacío (`EC_LANGUAGE=`) selecciona Sistema',
              'existentes conservan el idioma guardado',
              'Preferencias de Electron Cash: se conserva tras reiniciar',
              'el login ECD lo refleja al recargar, sin reiniciar el contenedor',
              'el README y la guía de usuario están disponibles en ocho idiomas')),
    )
    for text, phrases in language_contracts:
        normalized=' '.join(text.replace('**','').split())
        for phrase in phrases:
            assert phrase in normalized, f'missing language contract: {phrase}'
        assert not re.search(r'EC_LANGUAGE\s*=\s*es_ES', text), 'Spanish-specific language example'
        assert not re.search(r'English and Spanish are the only supported UI languages', text, re.I)
    for block in blocks(en):
        result=subprocess.run(['bash','-n'],input=block,text=True,capture_output=True)
        assert result.returncode==0,result.stderr
        for path in re.findall(r'(?:docker-compose[^\s:]*\.yml|scripts/[\w.-]+)',block):
            assert (ROOT/path).is_file(), path
    documents=list(dict.fromkeys([*documents,ROOT/'SECURITY.md',*sorted((ROOT/'docs').glob('*.md'))]))
    for document in documents:
        for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)',document.read_text()):
            if re.match(r'https?://|mailto:',target): continue
            path,_,anchor=target.partition('#')
            destination=document.parent/path if path else document
            assert destination.exists(), f'{document}: dead link {target}'
            if anchor and destination.suffix=='.md':
                headings=re.findall(r'^#{1,6}\s+(.+)$',destination.read_text(),re.M)
                slugs={re.sub(r'[^\w\s-]','',heading.lower()).replace(' ','-') for heading in headings}
                assert anchor in slugs,f'{document}: dead heading {target}'
    dockerfile=(ROOT/'docker/Dockerfile').read_text()
    assert 'GIT_SUBMODULE_SKIP=1 ./contrib/make_secp' in dockerfile
    from test_product_version import test_runtime_version_is_configured
    test_runtime_version_is_configured()
    sys.path.insert(0,str(ROOT/'docker'))
    from network_selection import custom_args, NetworkSelectionError
    for args in ('-L es_ES','-Lfr_FR','--lang=fr_FR','--language es_ES'):
        try:
            custom_args(args)
        except NetworkSelectionError as error:
            assert 'EC_LANGUAGE' in str(error)
        else:
            raise AssertionError('CLI bypass of language policy')
    sys.path.insert(0,str(ROOT/'scripts'))
    from ci import require_frozen_candidate, ValidationError
    from ci import validate_image_reuse, _context_input_manifest
    import stat
    inputs=_context_input_manifest(ROOT, ROOT/'docker/auth-session/Dockerfile')['inputs']
    descriptor={'context':str(ROOT),'configuration_sha256':'verified-config','inputs':inputs}
    proof={'status':'PASS','configuration_sha256':'verified-config','inputs':inputs,'image_id':'sha256:'+'a'*64,
           'input_modes':{p:format(stat.S_IMODE((ROOT/p).lstat().st_mode),'04o') for p in inputs}}
    validate_image_reuse(descriptor,proof)
    for key,value in [('status','FAIL'),('configuration_sha256','stale'),('inputs',{}),('input_modes',{}),('image_id','unverified')]:
        try:validate_image_reuse(descriptor,dict(proof,**{key:value}))
        except ValidationError:pass
        else:raise AssertionError('stale/unverified image reuse accepted: '+key)
    optimized=subprocess.run([sys.executable,'-O',str(ROOT/'scripts/ci.py'),'fast'],
                             text=True,capture_output=True,timeout=30)
    assert optimized.returncode!=0 and 'requires Python assertions' in optimized.stderr
    identity={'head':'base','source_fingerprint':'source','working_tree_diff_sha256':'diff',
              'untracked_source_manifest_sha256':'untracked'}
    require_frozen_candidate(identity,dict(identity))
    for key in identity:
        changed=dict(identity); changed[key]='different'
        try:
            require_frozen_candidate(identity,changed)
        except ValidationError:
            pass
        else:
            raise AssertionError('mutated source was accepted')
    env=dict(os.environ,BASIC_AUTH_PASSWORD='synthetic-doc-check',DISPLAY=':0',HW_USB_GID='10001')
    for overlays in ([],['headless'],['headless','rpc'],['gui'],['gui','hw']):
        command=['docker','compose','--env-file',str(ROOT/'.env.example'),'-f',str(ROOT/'docker-compose.yml')]
        for overlay in overlays: command+=['-f',str(ROOT/f'docker-compose.{overlay}.yml')]
        model=json.loads(subprocess.run(command+['config','--format','json'],env=env,check=True,
                                         text=True,capture_output=True).stdout)
        for name,service in model['services'].items():
            assert service.get('read_only') and not service.get('privileged'),name
            assert service.get('cap_drop')==['ALL'] and 'no-new-privileges:true' in service['security_opt'],name
            assert int(service['pids_limit'])>0 and int(service['mem_limit'])>0 and float(service['cpus'])>0,name
            assert service['logging']['options']=={'max-size':'10m','max-file':'3'},name
            assert not service.get('devices') or (name=='electron-cash' and 'hw' in overlays),name
    print('PASS documentation examples/default contract, bash syntax, command files and local links')


if __name__=='__main__': main()
