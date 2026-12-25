#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from validate import load,ROOT
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--output',default=str(ROOT/'website/catalog.json')); ap.add_argument('--obs-base',default='https://obs.example.invalid/huaweicloud-quickstarts'); args=ap.parse_args(); items=[]
    for p in sorted((ROOT/'solutions').glob('**/manifest.yaml')):
        m=load(p); meta=m['metadata']; spec=m['spec']; vs=[]
        for v in spec.get('variants',[]): vs.append({'id':v['id'],'name':v['name'],'template_url':f"{args.obs_base}/solutions/{meta['id']}/{meta['version']}/deploy/{v['id']}.zip",'rfs_url_status':'candidate'})
        items.append({'id':meta['id'],'name':meta['name'],'version':meta['version'],'description':meta.get('description',''),'category':spec['category'],'status':spec['lifecycle'],'deployment_engine':spec['engine'],'default_site':spec.get('defaultSite','international'),'variants':vs,'source_path':str(p.parent.relative_to(ROOT)).replace('\\','/'),'website_slug':spec.get('websiteSlug',meta['id']),'grape':spec.get('grape',{'enabled':False})})
    out=Path(args.output); out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps({'schema_version':'1.0','generated_by':'tools/generate_catalog.py','solutions':items},ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); print(f'Wrote {out} with {len(items)} solution(s).')
if __name__=='__main__': main()
