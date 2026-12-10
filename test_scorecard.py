import csv, tempfile, unittest, zipfile
from pathlib import Path
from import_scorecard import build, cip_code, validate, STATES

class ScorecardTests(unittest.TestCase):
    def test_cip_formats(self):
        for value in ('51.38','5138','5138.0'):
            self.assertEqual(cip_code(value),'5138')
        self.assertEqual(cip_code('51.39'),'5139')
        self.assertEqual(cip_code('PrivacySuppressed'),'')
    def test_join_and_missing(self):
        with tempfile.TemporaryDirectory() as d:
            a,b=Path(d)/'a.zip',Path(d)/'b.zip'
            with zipfile.ZipFile(a,'w') as z:
                z.writestr('i.csv','UNITID,INSTNM,STABBR,PREDDEG,HIGHDEG,CURROPER,TUITIONFEE_IN\n100,Example A,TX,2,2,1,PrivacySuppressed\n200,Closed,CA,2,2,0,200\n300,Outside,PR,2,2,1,300\n')
            with zipfile.ZipFile(b,'w') as z:
                z.writestr('p.csv','UNITID,CIPCODE,CREDLEV,CIPDESC\n100,51.38,3,Nursing\n100,5138.0,3,Nursing\n200,51.39,2,Nursing\n')
            schools=build(a,b)['institutions']
            self.assertEqual(len(schools),1)
            self.assertIsNone(schools[0]['tuition_in'])
            self.assertEqual(len(schools[0]['nursing']),1)
            with self.assertRaises(ValueError):
                validate({'institutions':schools})
    def test_coverage_gate(self):
        schools=[{'state':state,'nursing':[1]} for state in STATES for _ in range(20)]
        self.assertEqual(len(validate({'institutions':schools})['institutions']),1020)
if __name__=='__main__': unittest.main()
