#!/usr/bin/env python3
from pathlib import Path
import json,re,sys
ROOT=Path(__file__).resolve().parents[1]
ID_RE=re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$'); SEMVER_RE=re.compile(r'^[0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.-]+)?$')
def parse_yaml_minimal(path):
    # Simple fallback for this repository; PyYAML is optional.
    out={}; stack=[(0,out)]
    for raw in path.read_text(encoding='utf-8').splitlines():
        line=raw.split('#',1)[0].rstrip()
        if not line.strip() or ':' not in line: continue
        indent=len(line)-len(line.lstrip()); text=line.strip(); key,val=text.split(':',1); key=key.strip(); val=val.strip()
        while stack and indent<stack[-1][0]: stack.pop()
        target=stack[-1][1]
        if val: target[key]=val.strip('"\'')
        else: target[key]={}; stack.append((indent+2,target[key]))
    return out
def load(path):
    try:
        import yaml; return yaml.safe_load(path.read_text(encoding='utf-8'))
    except Exception: return parse_yaml_minimal(path)
def validate_manifest(path):
    m=load(path); errors=[]
    for k in ['apiVersion','kind','metadata','spec']:
        if k not in m: errors.append(f'{path}: missing {k}')
    if m.get('apiVersion')!='quickstart.huaweicloud.com/v1alpha1': errors.append(f'{path}: unsupported apiVersion')
    if m.get('kind')!='Solution': errors.append(f'{path}: kind must be Solution')
    meta=m.get('metadata',{}); spec=m.get('spec',{})
    if not ID_RE.match(str(meta.get('id',''))): errors.append(f'{path}: invalid metadata.id')
    if not SEMVER_RE.match(str(meta.get('version',''))): errors.append(f'{path}: invalid metadata.version')
    if spec.get('engine')!='rfs': errors.append(f'{path}: spec.engine must be rfs')
    if spec.get('defaultSite','international')!='international': errors.append(f'{path}: defaultSite must be international')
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
