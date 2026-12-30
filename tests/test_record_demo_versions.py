#!/usr/bin/env python3
"""Focused checks for demo version and provenance guards."""
import importlib.util
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('record_demo', ROOT/'scripts/record_demo.py')
demo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(demo)

def main():
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        (root/'VERSION').write_text('1.0.2\n')
        (root/'.env.example').write_text('EC_VERSION=4.4.8\n')
        versions = demo.expected_versions(root)
        assert versions == {'product':'1.0.2','electron_cash':'4.4.8'}
        assert demo.title_matches([('ElectronCashi4.4.8', [])], '4.4.8')
        assert not demo.title_matches([('ElectronCashi4.4.7', [])], '4.4.8')
        assert not demo.title_matches([('ElectronCash4.4.80', [])], '4.4.8')
        (root/'.env.example').write_text('EC_VERSION=4.4.8\nEC_VERSION=4.4.7\n')
        try: demo.expected_versions(root)
        except ValueError: pass
        else: raise AssertionError('duplicate version accepted')
    demo.require_runtime_versions('1.0.2', '4.4.8', versions)
    try: demo.require_runtime_versions('1.0.2', '4.4.7', versions)
    except RuntimeError: pass
    else: raise AssertionError('runtime version mismatch accepted')
    source = {'head':'a', 'dirty':False, 'inputs':{'script':'sha1','requirements':'sha2'}}
    report = {'expected_versions':versions,'source':source,'settings':{'fps':12},'runtime':{'image_id':'sha256:one'}}
    new_head = {'head':'b','dirty':True,'inputs':source['inputs']}
    demo.check_candidate_provenance(report,versions,new_head,{'fps':12},{'image_id':'sha256:one'})
    for key, changed in [('expected_versions',{'product':'1.0.3'}),('source',{'inputs':{'script':'changed','requirements':'sha2'}}),('source',{'inputs':{'script':'sha1','requirements':'changed'}}),('settings',{'fps':13}),('runtime',{'image_id':'sha256:two'})]:
        values = {k:report[k] for k in ('expected_versions','source','settings','runtime')}
        values[key] = changed
        try: demo.check_candidate_provenance(report,values['expected_versions'],values['source'],values['settings'],values['runtime'])
        except AssertionError: pass
        else: raise AssertionError(f'changed {key} accepted')
    print('PASS demo version and candidate provenance guards')

if __name__ == '__main__': main()
