"""Build an offline career snapshot from BLS Table 1.2 and NCES CIP/SOC crosswalk.
Keep source modes distinct. If federal bulk retrieval fails, retain selected verified BLS facts.
"""
import argparse, json, math, re, os, tempfile, urllib.request, hashlib
from pathlib import Path
from openpyxl import load_workbook
from program_intelligence import ROOT, cip6
BLS='https://www.bls.gov/emp/ind-occ-matrix/occupation.xlsx'
NCES='https://nces.ed.gov/ipeds/cipcode/Files/CIP2020_SOC2018_Crosswalk.xlsx'
def fetch(url,path):
    req=urllib.request.Request(url,headers={'User-Agent':'iCAPP public academic research data importer'})
    with urllib.request.urlopen(req,timeout=35) as r:
        b=r.read(30*1024*1024+1)
    if len(b)>30*1024*1024 or not b.startswith(b'PK'):raise ValueError('Expected XLSX')
    path.write_bytes(b)
    return hashlib.sha256(b).hexdigest()
def num(x):
    try:
        n=float(str(x).replace(',','').replace('$','').strip())
        return n if math.isfinite(n) else None
    except (ValueError,TypeError):return None
def parse_bls(path):
    book=load_workbook(path,read_only=True,data_only=True)
    try:
        for sheet in book:
            records={};header=False
            for row in sheet.iter_rows(values_only=True):
                cells=[str(x or '').strip() for x in row]
                if not header:
                    if len(cells)>=15 and '2025 National Employment Matrix' in cells[0] and '2025' in cells[11] and '2035' in cells[8]:
                        header=True
                    continue
                if len(cells)<15 or not re.fullmatch(r'\d{2}-\d{4}',cells[1]) or cells[2].lower()!='line item':continue
                soc=cells[1];w=num(row[11]);g=num(row[8]);o=num(row[10])
                if w is not None and w<0:w=None
                if o is not None and o<0:o=None
                if soc in records:raise ValueError('Duplicate SOC')
                records[soc]=dict(soc=soc,title=cells[0],wage=round(w) if w is not None else None,growth=g,openings=round(o*1000) if o is not None else None,education=cells[12],experience=cells[13],training=cells[14],cips=[],aliases='',mapping='none')
            if header and len(records)>500 and '29-1141' in records:return records
        raise ValueError('BLS 2025-35 table not found or incomplete')
    finally:book.close()
def parse_crosswalk(path):
    book=load_workbook(path,read_only=True,data_only=True)
    try:
        for sheet in book:
            mapping={};cols=None
            for row in sheet.iter_rows(values_only=True):
                if cols is None:
                    h=[re.sub(r'[^a-z0-9]','',str(x or '').lower()) for x in row]
                    c=[i for i,v in enumerate(h) if 'cip' in v and 'code' in v and 'title' not in v]
                    s=[i for i,v in enumerate(h) if 'soc' in v and 'code' in v and 'title' not in v]
                    if len(c)==1 and len(s)==1:cols=(c[0],s[0])
                    continue
                if max(cols)>=len(row):continue
                cip=cip6(row[cols[0]]);soc=str(row[cols[1]] or '').strip()
                if cip and re.fullmatch(r'\d{2}-\d{4}',soc):mapping.setdefault(soc,set()).add(cip)
            if sum(map(len,mapping.values()))>1000 and '29-1141' in mapping:return mapping
        raise ValueError('CIP/SOC crosswalk schema or coverage not validated')
    finally:book.close()
def main():
    parser=argparse.ArgumentParser(description='Build career evidence; supply an official local workbook if federal network access is restricted.')
    parser.add_argument('--bls-workbook',type=Path)
    parser.add_argument('--crosswalk-workbook',type=Path)
    args=parser.parse_args()
    seed=json.loads((ROOT/'career_seed.json').read_text())
    data={r['soc']:dict(r) for r in seed['records']}
    sources={'bls':{'url':seed['source'],'mode':'selected published BLS rows, manually transcribed'},'crosswalk':{'url':NCES,'mode':'editorial exploration links; official bulk mapping unavailable'}}
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/'bls.xlsx';q=Path(d)/'crosswalk.xlsx'
        try:
            if args.bls_workbook:
                p=args.bls_workbook;h=hashlib.sha256(p.read_bytes()).hexdigest()
            else:h=fetch(BLS,p)
            data=parse_bls(p)
            sources['bls']={'url':BLS,'sha256':h,'mode':'operator-supplied BLS 2025-35 workbook, schema validated' if args.bls_workbook else 'official 2025-35 bulk workbook'}
            for r in seed['records']:
                if r['soc'] in data:data[r['soc']]['aliases']=r['aliases']
        except Exception as e:
            if args.bls_workbook:raise
            print('BLS workbook unavailable:',type(e).__name__,str(e),flush=True)
        try:
            if args.crosswalk_workbook:
                q=args.crosswalk_workbook;h=hashlib.sha256(q.read_bytes()).hexdigest()
            else:h=fetch(NCES,q)
            mapping=parse_crosswalk(q)
            for soc,r in data.items():
                r['cips']=sorted(mapping.get(soc,set()));r['mapping']='NCES 2020 CIP / 2018 SOC crosswalk' if r['cips'] else 'none'
            sources['crosswalk']={'url':NCES,'sha256':h,'mode':'operator-supplied CIP/SOC crosswalk, schema validated' if args.crosswalk_workbook else 'official 2020 CIP / 2018 SOC crosswalk'}
        except Exception as e:
            if args.crosswalk_workbook:raise
            print('Crosswalk workbook unavailable:',type(e).__name__,str(e),flush=True)
            for r in seed['records']:
                if r['soc'] in data:data[r['soc']].update(cips=r['cips'],mapping='editorial exploration')
    index=json.loads((ROOT/'program_index.json').read_text())
    for r in data.values():r['cips']=[c for c in r['cips'] if c in index['groups']]
    result={'schema':1,'wage_year':2025,'projection_period':'2025–35','sources':sources,'occupation_count':len(data),'mapped_count':sum(bool(r['cips']) for r in data.values()),'records':sorted(data.values(),key=lambda r:r['title'].casefold())}
    tmp=ROOT/'careers.tmp';tmp.write_text(json.dumps(result,separators=(',',':')),encoding='utf-8');os.replace(tmp,ROOT/'careers.json')
    print('Career snapshot:',json.dumps({k:v for k,v in result.items() if k!='records'}),flush=True)
if __name__=='__main__':main()
