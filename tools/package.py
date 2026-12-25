#!/usr/bin/env python3
import argparse,hashlib,json,zipfile
from pathlib import Path
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--solution',required=True); ap.add_argument('--output',default='dist'); a=ap.parse_args(); src=Path(a.solution).resolve(); out=Path(a.output).resolve(); out.mkdir(parents=True,exist_ok=True)
    if not (src/'manifest.yaml').exists(): raise SystemExit(f'Missing {src}/manifest.yaml')
    archive=out/f'{src.name}.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(src.rglob('*')):
            if p.is_file(): z.write(p,p.relative_to(src))
    d=hashlib.sha256(archive.read_bytes()).hexdigest(); (out/f'{src.name}.sha256').write_text(f'{d}  {archive.name}\n',encoding='utf-8'); print(json.dumps({'archive':str(archive),'sha256':d}))
if __name__=='__main__': main()
