"""Separate compact IPEDS program index; preserves the existing ML catalog fingerprint."""
import json, math, os, tempfile
from pathlib import Path
from import_scorecard import ipeds_rows, download, digest, code, number, ROOT

AWARDS={'20':'Certificate under 12 weeks','21':'Certificate 12 weeks to under 1 year','2':'Certificate 1 to under 2 years','3':'Associate degree','4':'Certificate 2 to under 4 years','5':'Bachelor degree','6':'Postbaccalaureate certificate','7':'Master degree','8':'Post-master certificate','17':'Research doctorate','18':'Professional practice doctorate','19':'Other doctorate'}
FIELDS={'11':'Computer and information sciences','14':'Engineering','13':'Education','26':'Biological and biomedical sciences','51':'Health professions','52':'Business','42':'Psychology','43':'Public safety and security','24':'Liberal arts and sciences','27':'Mathematics and statistics','15':'Engineering technologies','12':'Personal and culinary services','47':'Mechanic and repair technologies','48':'Precision production','46':'Construction trades','50':'Visual and performing arts','45':'Social sciences'}
ALIASES={'nursing':('5138','5139'),'registered nursing':('513801',),'rn':('513801',),'practical nursing':('513901',),'lpn':('513901',),'lvn':('513901',),'nursing assistant':('513902',),'computer science':('110701',),'artificial intelligence':('110102',),'computer':('11',),'business':('52',),'engineering':('14',),'education':('13',),'biology':('26',),'health':('51',),'psychology':('42',),'accounting':('520301',)}
TITLES={'513801':'Registered nursing / registered nurse','513901':'Licensed practical / vocational nurse training','513902':'Nursing assistant / aide and patient care assistant','110701':'Computer science','110102':'Artificial intelligence','520301':'Accounting'}
def cip6(value):
    try:
        n=float(value)
        if not math.isfinite(n) or n<0: return ''
        x=round(n*10000) if n<100 else int(n)
        s=str(x).zfill(6)
        return s if len(s)==6 and s[2:]!='0000' and s!='999999' else ''
    except (ValueError,TypeError,OverflowError): return ''
def award(value):
    v=str(value).strip().lower()
    return v if v in AWARDS else code(v)
def build_index(catalog,archive):
    ids={s['id'] for s in catalog['institutions']}
    index={}
    for r in ipeds_rows(archive,{'UNITID','CIPCODE','AWLEVEL','CTOTALT','MAJORNUM'}):
        uid=code(r['UNITID']);cip=cip6(r['CIPCODE']);lev=award(r['AWLEVEL'])
        n=number(r['CTOTALT'])
        if uid not in ids or not cip or lev not in AWARDS or code(r['MAJORNUM'])!='1' or not n or int(n)!=n: continue
        key=(cip,lev,uid)
        if key in index: raise ValueError('Duplicate first-major record: '+str(key))
        index[key]=int(n)
    groups={}
    for (cip,lev,uid),n in sorted(index.items()):
        groups.setdefault(cip,[]).append([uid,lev,n])
    if len(index)<10000 or len(groups)<100 or len({uid for cip,lev,uid in index})<1000: raise ValueError('Incomplete academic program index')
    return {'provider':'IPEDS','release':catalog['field_release'],'archive_sha256':digest(archive),'groups':groups,'records':len(index),'institution_count':len({uid for cip,lev,uid in index})}
def select_codes(index,query):
    q=query.strip().lower()
    if not q:return []
    prefix=ALIASES.get(q)
    if prefix is None:
        q=q.replace('.','')
        if q.isdigit() and len(q) in (2,4,6):prefix=(q,)
        else:
            prefix=tuple(c for c,t in TITLES.items() if q in t.lower())+tuple(c for c,t in FIELDS.items() if q in t.lower())
    return [c for c in index['groups'] if any(c.startswith(p) for p in prefix)]
def search(index,catalog,query,state='',credential='',page=1,limit=25,*,budget=None,residency='in'):
    schools={s['id']:s for s in catalog['institutions']}
    result=[]
    codes=select_codes(index,query)
    for cip in codes:
        for uid,lev,n in index['groups'][cip]:
            s=schools.get(uid)
            if not s or (state and s['state']!=state) or (credential and lev!=credential):continue
            result.append({'id':uid,'name':s['name'],'city':s['city'],'state':s['state'],'cip':cip,'title':TITLES.get(cip,FIELDS.get(cip[:2],'Academic field')+' (CIP '+cip[:2]+'.'+cip[2:]+')'),'credential':lev,'credential_label':AWARDS[lev],'awards':n,'source':s['source']})
    if budget is None:
        result.sort(key=lambda r:(r['name'].casefold(),r['cip'],r['credential']))
    else:
        key='tuition_in' if residency=='in' else 'tuition_out'
        def rank(r):
            cost=schools[r['id']].get(key)
            group=2 if cost is None or cost==0 else 0 if cost<=budget else 1
            return (group,cost if cost is not None and cost>0 else float('inf'),r['name'].casefold(),r['cip'],r['credential'])
        result.sort(key=rank)
    start=(page-1)*limit
    return {'total':len(result),'institution_count':len({r['id'] for r in result}),'page':page,'limit':limit,'results':result[start:start+limit],'release':index['release'],'warning':'Positive first-major awards in 2023-24; not current program availability, admission requirements, or nursing approval. Counts are awards, not unique people; NCES may impute nonresponse.'}
def main():
    catalog=json.loads((ROOT/'scorecard_catalog.json').read_text())
    if catalog.get('provider')!='IPEDS':raise ValueError('IPEDS catalog required')
    url=catalog['field_url']
    if not url.startswith('https://nces.ed.gov/ipeds/datacenter/data/'):raise ValueError('Unexpected source')
    with tempfile.TemporaryDirectory() as d:
        archive=Path(d)/'programs.zip';download(url,archive)
        if digest(archive)!=catalog['field_sha256']:raise ValueError('Archive revision mismatch; rebuild catalog first')
        index=build_index(catalog,archive)
        target=ROOT/'program_index.json';tmp=target.with_suffix('.tmp')
        tmp.write_text(json.dumps(index,separators=(',',':')),encoding='utf-8');os.replace(tmp,target)
        print('Program index:',index['records'],'award records;',len(index['groups']),'CIP fields;',index['institution_count'],'institutions')
if __name__=='__main__':main()
