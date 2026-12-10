"""Browser smoke check for live-local iCAPP UI against the fitted artifact."""
import json, os, subprocess, sys, time, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from real_ml import raw_features

def main():
    catalog=json.loads(Path('scorecard_catalog.json').read_text())
    anchor=next(s for s in catalog['institutions'] if s['level']=='2' and raw_features(s) is not None)
    env={**os.environ,'ICAPP_DISABLE_AUTO_IMPORT':'1'}
    server=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8765'],env=env)
    try:
        for _ in range(50):
            try:
                with urllib.request.urlopen('http://127.0.0.1:8765/health',timeout=1): break
            except Exception: time.sleep(.2)
        else: raise RuntimeError('Application did not start')
        with sync_playwright() as p:
            browser=p.chromium.launch()
            page=browser.new_page()
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto('http://127.0.0.1:8765',wait_until='networkidle')
            expect(page.locator('#nationalCount')).to_have_text(f"{len(catalog['institutions']):,}")
            page.get_by_role('button',name='Nationwide Discovery',exact=True).click()
            page.locator('#natQuery').fill(anchor['name'])
            page.locator('#natSearch').click()
            card=page.locator('#natResults .result').filter(has=page.get_by_role('heading',name=anchor['name'],exact=True)).first
            card.get_by_role('button',name='Find similar colleges').click()
            expect(page.locator('#mlStatus')).to_contain_text('Anchor: '+anchor['name'])
            expect(page.locator('#realModelStatus')).to_contain_text('Four clusters')
            first=page.locator('#mlResults .result').first
            accept=first.get_by_role('button',name='Accept for further review')
            expect(accept).to_be_disabled()
            first.get_by_role('checkbox').check()
            expect(accept).to_be_enabled()
            accept.click()
            expect(page.locator('#mlReviewed')).to_contain_text('Accepted for further review')
            first.get_by_role('button',name='Reject recommendation').click()
            expect(page.locator('#mlReviewed')).to_contain_text('Rejected')
            page.get_by_role('button',name='Clear decision').click()
            expect(page.locator('#mlReviewed')).to_have_text('No decisions recorded.')
            page.get_by_role('button',name='Affordability Intelligence',exact=True).click()
            expect(page.locator('#costResults .result').first).to_be_visible()
            assert not errors, errors
            browser.close()
        print('Browser smoke passed: national search, real ML, source review, acceptance/rejection, clearing, affordability.')
    finally:
        server.terminate()
        server.wait(timeout=10)
if __name__=='__main__': main()
