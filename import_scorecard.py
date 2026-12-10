"""Build a compact public College Scorecard catalog from official bulk CSV files.
Run: python import_scorecard.py
Optional local archives: --institution ZIP --program ZIP.
No API key, no student data. Atomic output; never replace existing catalog on failure.
"""
import argparse, csv, io, json, math, os, tempfile, urllib.request, zipfile, hashlib
from pathlib import Path
ROOT = Path(__file__).resolve().parent
BASE = 'https://ed-public-download.scorecard.network/downloads/'
INST = BASE + 'Most-Recent-Cohorts-Institution_11022026.zip'
PROG = BASE + 'Most-Recent-Cohorts-Field-of-Study_10152026.zip'
RELEASES = [
    (INST, PROG, '2026-11-02', '2026-10-15'),
    (BASE+'Most-Recent-Cohorts-Institution_06102026.zip', BASE+'Most-Recent-Cohorts-Field-of-Study_06102026.zip', '2026-06-10', '2026-06-10'),
    (BASE+'Most-Recent-Cohorts-Institution_05192025.zip', 'https://data.ed.gov/dataset/9dc70e6b-8426-4d71-b9d5-70ce6094a3f4/resource/ff68afc4-6d23-459d-9f60-4006e4f85583/download/most-recent-cohorts-field-of-study_04172025.zip', '2025-05-19', '2025-04-17'),
]
STATES = set('AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY'.split())
def rows(path, required):
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            if not name.lower().endswith('.csv') or name.startswith('__MACOSX'): continue
            with z.open(name) as raw:
                reader = csv.DictReader(io.TextIOWrapper(raw, encoding='utf-8-sig', newline=''))
                if required.issubset(reader.fieldnames or []):
                    yield from reader
                    return
    raise ValueError('Expected Scorecard CSV schema not found: '+str(required))
def number(value):
    try:
        n = float(value)
        return n if math.isfinite(n) and n >= 0 else None
    except (ValueError, TypeError): return None
def code(value):
    try: return str(int(float(value)))
    except (ValueError, TypeError, OverflowError): return ''
def cip_code(value):
    try:
        n=float(value)
        if not math.isfinite(n): return ''
        return str(round(n*100) if n<100 else int(n)).zfill(4)
    except (ValueError, TypeError): return ''
def build(inst, prog):
    schools = {}
    for r in rows(inst, {'UNITID','INSTNM','STABBR','PREDDEG','HIGHDEG'}):
        if r['STABBR'] not in STATES or code(r.get('CURROPER')) == '0': continue
        uid=code(r['UNITID'])
        if not uid: continue
        schools[uid] = dict(id=uid,name=r['INSTNM'],city=r.get('CITY',''),state=r['STABBR'],predominant=code(r['PREDDEG']),highest=code(r['HIGHDEG']),ownership=code(r.get('CONTROL')),tuition_in=number(r.get('TUITIONFEE_IN')),tuition_out=number(r.get('TUITIONFEE_OUT')),enrollment=number(r.get('UGDS')),completion=number(r.get('C150_4')),nursing=[],source='https://collegescorecard.ed.gov/school/?'+uid)
    for r in rows(prog, {'UNITID','CIPCODE','CREDLEV'}):
        uid=code(r['UNITID'])
        cip=cip_code(r['CIPCODE'])
        if uid in schools and cip in ('5138','5139'):
            credential=code(r['CREDLEV'])
            entry={'cip':cip,'credential':credential,'title':r.get('CIPDESC','')}
            if entry not in schools[uid]['nursing']: schools[uid]['nursing'].append(entry)
    if not schools or not any(s['nursing'] for s in schools.values()): raise ValueError('No schools or nursing fields matched; refusing incomplete import')
    return {'source':'https://collegescorecard.ed.gov/data/','institution_release':'2026-11-02','field_release':'2026-10-15','institutions':sorted(schools.values(),key=lambda s:s['name'].casefold())}
def download(url,path):
    request=urllib.request.Request(url,headers={'User-Agent':'iCAPP academic public-data importer/1.5.1'})
    with urllib.request.urlopen(request,timeout=45) as response, open(path,'wb') as f:
        size=0
        while True:
            chunk=response.read(1024*1024)
            if not chunk: break
            size+=len(chunk)
            if size>100*1024*1024: raise ValueError('Archive exceeds 100 MB limit')
            f.write(chunk)
    if not zipfile.is_zipfile(path): raise ValueError('Response is not a valid ZIP archive')
def digest(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()
def validate(catalog):
    schools=catalog['institutions']
    count=len(schools)
    nursing=sum(bool(s['nursing']) for s in schools)
    coverage={s['state'] for s in schools}
    if count<1000 or nursing<100 or coverage!=STATES:
        raise ValueError(f'Incomplete national catalog: {count} institutions, {nursing} nursing records, {len(coverage)} jurisdictions')
    return catalog
def write_catalog(catalog,out):
    tmp=out.with_suffix('.tmp')
    tmp.write_text(json.dumps(catalog,separators=(',',':')),encoding='utf-8')
    os.replace(tmp,out)
    print('iCAPP imported',len(catalog['institutions']),'institutions; nursing field records:',sum(bool(s['nursing']) for s in catalog['institutions']),flush=True)
def import_public_catalog(out=None):
    out=out or ROOT/'scorecard_catalog.json'
    errors=[]
    with tempfile.TemporaryDirectory() as d:
        a,b=Path(d)/'institutions.zip',Path(d)/'programs.zip'
        for inst_url,prog_url,inst_date,prog_date in RELEASES:
            try:
                print('iCAPP attempting Scorecard release',inst_date,prog_date,flush=True)
                download(inst_url,a);download(prog_url,b)
                catalog=validate(build(a,b))
                catalog.update(institution_release=inst_date,field_release=prog_date,
                    institution_url=inst_url,field_url=prog_url,
                    institution_sha256=digest(a),field_sha256=digest(b))
                write_catalog(catalog,out)
                return catalog
            except Exception as e:
                errors.append(f'{inst_date}: {type(e).__name__}: {e}')
                print('iCAPP import attempt failed:',errors[-1],flush=True)
    raise RuntimeError('All official release attempts failed: '+'; '.join(errors))
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--institution');p.add_argument('--program')
    args=p.parse_args()
    if bool(args.institution)!=bool(args.program): p.error('Supply both local archives, or neither.')
    if not args.institution: import_public_catalog();return
    catalog=validate(build(args.institution,args.program))
    catalog.update(institution_release='local archive; date not verified',field_release='local archive; date not verified',
        institution_sha256=digest(args.institution),field_sha256=digest(args.program))
    write_catalog(catalog,ROOT/'scorecard_catalog.json')
if __name__=='__main__': main()
