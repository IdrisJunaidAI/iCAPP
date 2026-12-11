"""Mocked provider browser acceptance; no live emails or real account creation."""
import json, os, subprocess, sys, time, urllib.request
from playwright.sync_api import sync_playwright, expect

def main():
    env={**os.environ,'ICAPP_DISABLE_AUTO_IMPORT':'1','ICAPP_AUTH_PILOT':'0'}
    server=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8766'],env=env)
    try:
        for _ in range(50):
            try:
                with urllib.request.urlopen('http://127.0.0.1:8766/health',timeout=1):break
            except Exception:time.sleep(.2)
        else:raise RuntimeError('Server did not start')
        with sync_playwright() as p:
            browser=p.chromium.launch()
            page=browser.new_page()
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            uid='00000000-0000-4000-8000-000000000001'
            cloud=[]
            provider='https://oxgcgfhxpdkqxmvhayeq.supabase.co'
            page.route('**/api/account/config',lambda r:r.fulfill(json={'enabled':True,'url':provider,'key':'sb_publishable_mock','mode':'email_password_pilot'}))
            def mock(route):
                req=route.request; path=req.url[len(provider):];method=req.method
                headers={'access-control-allow-origin':'*','access-control-allow-headers':'apikey,content-type,authorization,prefer','access-control-allow-methods':'GET,POST,PATCH,DELETE,OPTIONS'}
                if method=='OPTIONS':return route.fulfill(status=204,headers=headers)
                if path=='/auth/v1/otp':data={}
                elif path=='/auth/v1/token?grant_type=password':data={'access_token':'mock-access','expires_in':3600,'user':{'id':uid}}
                elif path=='/auth/v1/user':data={'id':uid,'email_confirmed_at':'2026-12-10T00:00:00Z','is_anonymous':False}
                elif path.startswith('/auth/v1/logout'):return route.fulfill(status=204,headers=headers)
                elif path.startswith('/rest/v1/student_workspaces'):
                    assert req.headers.get('authorization')=='Bearer mock-access'
                    if method in ('POST','PATCH'):
                        v=json.loads(req.post_data);cloud[:]=[{'revision':v['revision'],'payload':v['payload']}]
                        data=cloud
                    elif method=='DELETE':data=cloud[:];cloud.clear()
                    else:data=cloud
                else:raise AssertionError(path)
                route.fulfill(json=data,headers=headers)
            page.route(provider+'/**',mock)
            page.goto('http://127.0.0.1:8766',wait_until='networkidle')
            page.get_by_role('button',name='Application Planner',exact=True).click()
            page.locator('#tasks input').first.check()
            page.get_by_role('button',name='Application Companion',exact=True).click()
            page.locator('#companionRoute').select_option('transfer')
            page.get_by_role('button',name='Build application plan').click()
            expect(page.locator('#companionTasks input')).to_have_count(8)
            page.locator('#companionTasks input').first.check()
            page.get_by_role('button',name='Integrated Journey',exact=True).click()
            page.locator('#integratedSubject').fill('guest-only-test-interest')
            page.locator('#integratedRoute').select_option('transfer')
            expect(page.locator('#integratedSummary')).to_contain_text('1 / 6 illustrative tasks')
            page.locator('#accountNav').click()
            expect(page.locator('#accountGuest')).to_be_visible()
            def login():
                page.locator('#accountEmail').fill('pilot@example.invalid')
                expect(page.locator('#accountOtpBox')).to_be_hidden()
                page.locator('#accountPassword').fill('mock-only-password')
                page.locator('#accountPasswordSignIn').click()
                expect(page.locator('#accountPassword')).to_have_value('')
                expect(page.locator('#accountMember')).to_be_visible()
            login()
            page.get_by_role('button',name='Integrated Journey',exact=True).click()
            expect(page.locator('#integratedSubject')).to_have_value('')
            expect(page.locator('#integratedRoute')).to_have_value('first_year')
            expect(page.locator('#integratedSummary')).to_contain_text('0 / 6 illustrative tasks')
            page.locator('#integratedSubject').fill('account-only-test-interest')
            page.get_by_role('button',name='Application Companion',exact=True).click()
            expect(page.locator('#companionTasks input')).to_have_count(0)
            expect(page.locator('#companionExport')).to_be_disabled()
            page.get_by_role('button',name='Application Planner',exact=True).click()
            expect(page.locator('#tasks input').first).not_to_be_checked()
            page.locator('#tasks input').nth(1).check()
            page.locator('#accountNav').click()
            expect(page.locator('#accountSync')).to_contain_text('Unsaved changes')
            page.locator('#accountSave').click()
            expect(page.locator('#accountStatus')).to_have_text('Cloud copy saved.')
            assert '1' in cloud[0]['payload']['records']['task']
            assert '0' not in cloud[0]['payload']['records']['task']
            page.locator('#accountLogout').click()
            expect(page.locator('#accountGuest')).to_be_visible()
            page.get_by_role('button',name='Integrated Journey',exact=True).click()
            expect(page.locator('#integratedSubject')).to_have_value('')
            expect(page.locator('#integratedSummary')).to_contain_text('1 / 6 illustrative tasks')
            page.get_by_role('button',name='Application Planner',exact=True).click()
            expect(page.locator('#tasks input').first).to_be_checked()
            expect(page.locator('#tasks input').nth(1)).not_to_be_checked()
            page.locator('#accountNav').click()
            login()
            page.get_by_role('button',name='Application Planner',exact=True).click()
            expect(page.locator('#tasks input').nth(1)).to_be_checked()
            expect(page.locator('#tasks input').first).not_to_be_checked()
            page.locator('#accountNav').click()
            page.once('dialog',lambda d:d.accept())
            page.locator('#accountDelete').click()
            expect(page.locator('#accountStatus')).to_contain_text('Cloud workspace deleted')
            assert not cloud
            page.locator('#accountLogout').click()
            expect(page.locator('#accountGuest')).to_be_visible()
            assert not errors,errors
            assert page.evaluate("!JSON.stringify(localStorage).includes('mock-access')")
            browser.close()
        print('Mock account browser test passed: password interface, isolated guest/account, cloud save/reload/delete and logout.')
    finally:
        server.terminate();server.wait(timeout=10)
if __name__=='__main__':main()
