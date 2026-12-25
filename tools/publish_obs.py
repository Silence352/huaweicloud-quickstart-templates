#!/usr/bin/env python3
import argparse,os,shlex,subprocess
from pathlib import Path
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--solution',required=True); ap.add_argument('--version',required=True); ap.add_argument('--archive',required=True); ap.add_argument('--execute',action='store_true'); a=ap.parse_args(); archive=Path(a.archive).resolve(); target=f"{os.environ.get('OBS_PREFIX','solutions')}/{Path(a.solution).name}/{a.version}/{archive.name}"; cmd=os.environ.get('OBS_UPLOAD_COMMAND','obsutil cp {archive} obs://{bucket}/{target}').format(archive=shlex.quote(str(archive)),bucket=shlex.quote(os.environ.get('OBS_BUCKET','<OBS_BUCKET>')),target=shlex.quote(target)); print(f'OBS target: {target}\nCommand: {cmd}')
    if not a.execute: print('Dry-run only. Add --execute in a controlled environment to upload.'); return
    if not os.environ.get('OBS_BUCKET'): raise SystemExit('OBS_BUCKET is required in execute mode')
    subprocess.run(cmd,shell=True,check=True)
if __name__=='__main__': main()
