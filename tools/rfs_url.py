#!/usr/bin/env python3
import argparse,json
from urllib.parse import urlencode,urlparse,parse_qs
SITES={'china':{'base':'https://console.huaweicloud.com/rf/','region':'cn-north-4','locale':'zh-cn'},' international':{'base':'https://console-intl.huaweicloud.com/rf/','region':'ap-southeast-3','locale':'zh-cn'}}
SITES['international']=SITES.pop(' international'); FIELDS=['region','locale','templateUrl','stackName','stackDescription']
def build(site,fields):
    c=SITES[site]; return c['base']+'?'+urlencode({k:fields.get(k,'') for k in FIELDS[:2]})+'#/console/stack/stackCreate?'+urlencode({k:fields.get(k,'') for k in FIELDS[2:]})
def parse(value):
    u=urlparse(value); host=u.hostname or ''; site='international' if host=='console-intl.huaweicloud.com' else 'china' if host=='console.huaweicloud.com' else 'china'; marker='/console/stack/stackCreate?'
    if marker not in (u.fragment or ''): return {'site':site,'valid':False,'fields':{k:'' for k in FIELDS}}
    inner=parse_qs((u.fragment or '').split(marker,1)[1]); outer=parse_qs(u.query); f={k:outer.get(k,[''])[0] for k in FIELDS[:2]}; f.update({k:inner.get(k,[''])[0] for k in FIELDS[2:]}); return {'site':site,'valid':True,'fields':f}
def main():
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd',required=True); b=sub.add_parser('build'); b.add_argument('--site',choices=SITES,default='international'); [b.add_argument('--'+k,default='') for k in FIELDS]; p=sub.add_parser('parse'); p.add_argument('url'); a=ap.parse_args()
    if a.cmd=='build': f={k:getattr(a,k) for k in FIELDS}; print(json.dumps({'status':'candidate','url':build(a.site,f),'missing':[k for k in FIELDS if not f[k]]},ensure_ascii=False,indent=2))
    else: print(json.dumps(parse(a.url),ensure_ascii=False,indent=2))
if __name__=='__main__': main()
