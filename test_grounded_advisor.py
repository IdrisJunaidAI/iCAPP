import os, unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from main import app
from grounded_advisor import generate, authorize_generation

class AdvisorTests(unittest.TestCase):
    def setUp(self):self.c=TestClient(app)
    def ask(self,**kw):return self.c.post('/api/advisor/ask',json={'question':'registered nursing in Texas',**kw})
    def test_program_retrieval_and_citations(self):
        d=self.ask(subject='registered nursing',state='TX',credential='3',budget=5000).json()
        self.assertEqual(d['mode'],'evidence_retrieval')
        rows=[e for e in d['evidence'] if e['kind']=='program']
        self.assertTrue(rows)
        self.assertTrue(all('TX;' in e['detail'] and '513801' in e['detail'] and 'Associate degree' in e['detail'] for e in rows))
        self.assertTrue(all(set(c['citations']) <= {e['id'] for e in d['evidence']} for c in d['claims']))
        self.assertTrue(d['human_review_required'])
    def test_anchor(self):
        d=self.ask(anchor_id='225423',state='TX').json()
        self.assertTrue(any(e['kind']=='similarity' for e in d['evidence']))
    def test_unknown(self):
        d=self.ask(question='zzzzunknown',subject='zzzznone').json()
        self.assertIn('No historical matches',d['answer'])
        self.assertFalse(any(e['kind']=='program' for e in d['evidence']))
    def test_funding_and_transfer(self):
        d=self.ask(question='FAFSA scholarship transfer credit').json()
        self.assertTrue(any('FAFSA' in e['title'] for e in d['evidence']))
        self.assertTrue(any('transfer' in e['title'].lower() for e in d['evidence']))
    def test_invalid(self):
        self.assertEqual(self.ask(state='XX').status_code,422)
        self.assertEqual(self.ask(credential='99').status_code,422)
        self.assertEqual(self.ask(budget=-1).status_code,422)
    def test_generation_requires_auth(self):
        with patch.dict(os.environ,{'OPENAI_API_KEY':'','ICAPP_LLM_MODEL':'','ICAPP_ADVISOR_ACCESS_TOKEN':''}):
            self.assertEqual(self.ask(generate=True).status_code,403)
    def test_generation_fallback(self):
        with patch('main.authorize_generation',return_value=True),patch('main.reserve_call',return_value=True),patch('main.generate',side_effect=ValueError('bad citations')):
            d=self.ask(generate=True).json()
            self.assertEqual(d['mode'],'evidence_retrieval_fallback')
            self.assertTrue(d['claims'])
    def test_mock_generation(self):
        with patch('main.authorize_generation',return_value=True),patch('main.reserve_call',return_value=True),patch('main.generate',return_value=[{'text':'Review reported awards.','citations':['E1']}]):
            self.assertEqual(self.ask(generate=True).json()['mode'],'llm_rag')
    def test_no_external_call_default(self):
        with patch('main.generate') as g:
            self.assertEqual(self.ask().status_code,200)
            g.assert_not_called()
if __name__=='__main__':unittest.main()
