"""Build a compact public College Scorecard catalog from official bulk CSV files.
Run: python import_scorecard.py
Optional local archives: --institution ZIP --program ZIP.
No API key, no student data. Atomic output; never replace existing catalog on failure.
"""
import argparse, csv, io, json, math, os, tempfile, urllib.request, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent
BASE = 'https://ed-public-download.scorecard.network/downloads/'
INST = BASE + 'Most-Recent-Cohorts-Institution_11022026.zip'
PROG = BASE + 'Most-Recent-Cohorts-Field-of-Study_10152026.zip'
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
    except (ValueError, TypeError): return ''
def build(inst, prog):
    schools = {}
    for r in rows(inst, {'UNITID','INSTNM','STABBR','PREDDEG','HIGHDEG'}):
        if r['STABBR'] not in STATES or r.get('CURROPER') == '0': continue
        uid=code(r['UNITID'])
        if not uid: continue
        schools[uid] = dict(id=uid,name=r['INSTNM'],city=r.get('CITY',''),state=r['STABBR'],predominant=code(r['PREDDEG']),highest=code(r['HIGHDEG']),ownership=code(r.get('CONTROL')),tuition_in=number(r.get('TUITIONFEE_IN')),tuition_out=number(r.get('TUITIONFEE_OUT')),enrollment=number(r.get('UGDS')),completion=number(r.get('C150_4')),nursing=[],source='https://collegescorecard.ed.gov/school/?'+uid)
    for r in rows(prog, {'UNITID','CIPCODE','CREDLEV'}):
        uid=code(r['UNITID'])
        cip=r['CIPCODE'].strip().replace('.','').zfill(4)
        if uid in schools and cip in ('5138','5139'):
            credential=code(r['CREDLEV'])
            entry={'cip':cip,'credential':credential,'title':r.get('CIPDESC','')}
            if entry not in schools[uid]['nursing']: schools[uid]['nursing'].append(entry)
    if not schools or not any(s['nursing'] for s in schools.values()): raise ValueError('No schools or nursing fields matched; refusing incomplete import')
    return {'source':'https://collegescorecard.ed.gov/data/','institution_release':'2026-11-02','field_release':'2026-10-15','institutions':sorted(schools.values(),key=lambda s:s['name'].casefold())}
def download(url,path):
    with urllib.request.urlopen(url,timeout=120) as response, open(path,'wb') as f:
        while True:
            chunk=response.read(1024*1024)
            if not chunk: break
            f.write(chunk)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--institution');p.add_argument('--program')
    args=p.parse_args()
    with tempfile.TemporaryDirectory() as d:
        a=args.institution or str(Path(d)/'institutions.zip')
        b=args.program or str(Path(d)/'programs.zip')
        if not args.institution: download(INST,a)
        if not args.program: download(PROG,b)
        catalog=build(a,b)
        out=ROOT/'scorecard_catalog.json'
        tmp=out.with_suffix('.tmp')
        tmp.write_text(json.dumps(catalog,separators=(',',':')),encoding='utf-8')
        os.replace(tmp,out)
        print('Imported',len(catalog['institutions']),'institutions; nursing field records:',sum(bool(s['nursing']) for s in catalog['institutions']))
if __name__=='__main__': main()
