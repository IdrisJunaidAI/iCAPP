import unittest
from fastapi.testclient import TestClient
from main import app,CATALOG,REAL_MODEL,PROGRAM_INDEX
from governance import quality_snapshot
class GovernanceTests(unittest.TestCase):
    def test_release_quality(self):
        d=TestClient(app).get('/api/governance/quality').json()
        self.assertEqual(d['application_version'],'2.0.0')
        self.assertEqual(d['catalog_count'],len(CATALOG['institutions']))
        self.assertEqual(d['model_eligible'],REAL_MODEL['complete_count'])
        self.assertEqual(d['missing_tuition'],sum(x['tuition_in'] is None or x['tuition_out'] is None for x in CATALOG['institutions']))
        self.assertEqual(d['zero_tuition'],sum(x['tuition_in']==0 or x['tuition_out']==0 for x in CATALOG['institutions']))
        checks={x['id']:x['status'] for x in d['checks']}
        self.assertEqual(checks['DQ-01'],'pass')
        self.assertEqual(checks['DQ-02'],'pass')
        self.assertEqual(checks['ML-01'],'pass')
        self.assertEqual(checks['PR-01'],'pass')
    def test_missing_artifacts_fail_visible(self):
        d=quality_snapshot(None,None,None)
        self.assertEqual(d['catalog_count'],0)
        self.assertTrue(all(x['status']=='attention' for x in d['checks']))
    def test_mismatch(self):
        d=quality_snapshot(CATALOG,{**REAL_MODEL,'catalog_sha256':'invalid'},{**PROGRAM_INDEX,'archive_sha256':'invalid'})
        self.assertIsNone(d['model_metrics'])
        self.assertIsNone(d['program_records'])
        checks={x['id']:x['status'] for x in d['checks']}
        self.assertEqual(checks['ML-01'],'attention')
        self.assertEqual(checks['PR-01'],'attention')
    def test_workspace_script(self):
        r=TestClient(app).get('/workspace.js')
        self.assertEqual(r.status_code,200)
        self.assertIn('ICAPPWorkspace',r.text)
if __name__=='__main__':unittest.main()
