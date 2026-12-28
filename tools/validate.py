#!/usr/bin/env python3
from pathlib import Path
import json,re,sys

import yaml
ROOT=Path(__file__).resolve().parents[1]
ID_RE=re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$'); SEMVER_RE=re.compile(r'^[0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.-]+)?$')
def load(path):
    return yaml.safe_load(path.read_text(encoding='utf-8'))
def validate_manifest(path):
    try:
        m=load(path)
    except yaml.YAMLError as exc:
        return [f'{path}: invalid YAML: {exc}']
    if not isinstance(m,dict): return [f'{path}: expected a manifest mapping']
    errors=[]
    for k in ['apiVersion','kind','metadata','spec']:
        if k not in m: errors.append(f'{path}: missing {k}')
    if m.get('apiVersion')!='quickstart.huaweicloud.com/v1alpha1': errors.append(f'{path}: unsupported apiVersion')
    if m.get('kind')!='Solution': errors.append(f'{path}: kind must be Solution')
    meta=m.get('metadata',{}); spec=m.get('spec',{})
    if not ID_RE.match(str(meta.get('id',''))): errors.append(f'{path}: invalid metadata.id')
    if not SEMVER_RE.match(str(meta.get('version',''))): errors.append(f'{path}: invalid metadata.version')
    if spec.get('engine')!='rfs': errors.append(f'{path}: spec.engine must be rfs')
    if spec.get('defaultSite','international') not in ('international','china'): errors.append(f'{path}: defaultSite must be international or china')
    if not isinstance(spec.get('variants'),list) or not spec['variants']: errors.append(f'{path}: variants must be non-empty')
    return errors
def main():
    errors=[]; manifests=sorted((ROOT/'solutions').glob('**/manifest.yaml'))
    if not manifests: errors.append('No solution manifests found')
    for p in manifests:
        errors += validate_manifest(p)
        for name in ['README.md','CHANGELOG.md']:
            if not (p.parent/name).exists(): errors.append(f'{p.parent}: missing {name}')
    try:
        c=json.loads((ROOT/'website/catalog.json').read_text(encoding='utf-8'))
        if c.get('schema_version')!='1.0': errors.append('catalog schema_version must be 1.0')
    except Exception as e: errors.append(f'catalog invalid: {e}')
    if errors: print('\n'.join(errors)); return 1
    print(f'Validation passed for {len(manifests)} solution(s).'); return 0
if __name__=='__main__': sys.exit(main())
