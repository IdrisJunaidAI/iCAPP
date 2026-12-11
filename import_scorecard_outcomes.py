"""Attempt official College Scorecard institution downloads, independently of program archives.
No substitute values; preserve IPEDS outcomes if the federal archive is unavailable.
"""
import argparse, json, tempfile, os, re
from pathlib import Path
from import_scorecard import ROOT, RELEASES, download, digest, rows, code
from import_outcomes import numeric
def main():
    p=argparse.ArgumentParser(description='Prepare a separate Scorecard outcome artifact for review.')
    p.add_argument('--institution-archive',type=Path)
    p.add_argument('--release',help='Publisher archive release date YYYY-MM-DD; required for local files.')
    args=p.parse_args()
    if args.institution_archive and (not args.release or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',args.release)):p.error('Provide the publisher release date with the local archive.')
    base=json.loads((ROOT/'outcomes.json').read_text())
    ids={s['id'] for s in json.loads((ROOT/'scorecard_catalog.json').read_text())['institutions']}
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'scorecard.zip'
        for url,_,date,_ in ([('https://collegescorecard.ed.gov/data/',None,args.release,None)] if args.institution_archive else RELEASES):
            try:
                print('Trying official institution archive',url,flush=True)
                if args.institution_archive:path=args.institution_archive
                else:download(url,path)
                values={}
                for r in rows(path,{'UNITID','GRAD_DEBT_MDN','MD_EARN_WNE_P10'}):
                    uid=code(r['UNITID'])
                    if uid not in ids:continue
                    if uid in values:raise ValueError('Duplicate UNITID')
                    values[uid]={'median_debt':numeric(r['GRAD_DEBT_MDN']),'median_earnings':numeric(r['MD_EARN_WNE_P10'])}
                counts={k:sum(v[k] is not None for v in values.values()) for k in ('median_debt','median_earnings')}
                if min(counts.values())<1000:raise ValueError('Insufficient metric coverage: '+str(counts))
                out={'source':url,'release':date,'source_mode':'operator-supplied archive; date supplied by operator' if args.institution_archive else 'official download','sha256':digest(path),'coverage':counts,'records':values}
                tmp=ROOT/'scorecard_outcomes.tmp'
                tmp.write_text(json.dumps(out,separators=(',',':')),encoding='utf-8')
                os.replace(tmp,ROOT/'scorecard_outcomes.json')
                print('Scorecard outcome coverage',counts,flush=True)
                return
            except Exception as e:
                if args.institution_archive:raise
                print('Archive unavailable:',type(e).__name__,str(e),flush=True)
    print('No validated Scorecard archive; no debt or earnings values published.',flush=True)
if __name__=='__main__':main()
