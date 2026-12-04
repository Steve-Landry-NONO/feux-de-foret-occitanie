import concurrent.futures,hashlib,json,sys,urllib.request,urllib.parse
from pathlib import Path
from datetime import datetime,timezone
def extract(layer,key,filter_key,expected,prefix,out):
    def page(offset,count):
        query=dict(SERVICE='WFS',VERSION='2.0.0',REQUEST='GetFeature',TYPENAMES=layer,COUNT=count,STARTINDEX=offset,SORTBY=key+' A',CQL_FILTER=f"{filter_key}='31'",SRSNAME='EPSG:2154',OUTPUTFORMAT='application/json')
        url='https://data.geopf.fr/wfs/ows?'+urllib.parse.urlencode(query)
        with urllib.request.urlopen(url,timeout=30) as resp:
            raw=resp.read()
        data=json.loads(raw)
        assert data['numberMatched']==expected and data['numberReturned']==count and len(data['features'])==count, (prefix,offset,data.get('numberMatched'),data.get('numberReturned'))
        assert data['crs']['properties']['name'].endswith('::2154')
        assert all(f['properties'][filter_key]=='31' for f in data['features'])
        name=f'{prefix}-{offset:05}.json'
        (out/name).write_bytes(raw)
        print(name,len(raw),flush=True)
        return {'file':name,'url':url,'sha256':hashlib.sha256(raw).hexdigest(),'count':count}
    size=1000
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        futures=[executor.submit(page,offset,min(size,expected-offset)) for offset in range(0,expected,size)]
        pages=[f.result() for f in futures]
    ids=[f['properties'][key] for p in pages for f in json.loads((out/p['file']).read_bytes())['features']]
    assert ids==sorted(set(ids)), (prefix,len(ids),len(set(ids)))
    return pages
sources=[('IGNF_MASQUE-FORET.2021-2023:masque_foret','id','code_dpt',18310,'foret'),('ADMINEXPRESS-COG.2025:commune','code_insee','code_insee_du_departement',586,'communes')]
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    results=list(pool.map(lambda s:extract(*s,out),sources))
(out/'pages.json').write_text(json.dumps({'utc':datetime.now(timezone.utc).isoformat(),'pages':sum(results,[])},indent=2)+'\n')
