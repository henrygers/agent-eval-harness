"""Owner integration checks against two different, invented review decisions."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

here=Path(__file__).resolve().parent
examples=here/'examples'
def data(name):
    return examples/(name+'.jsonl')

class Plan(unittest.TestCase):
    def invoke(self,a,b,status,plan='planned'):
        command=[sys.executable,'-IB',here/'compare.py','--json',data(a),data(b)]
        if plan is not None:
            command+=['--expected',data(plan) if isinstance(plan,str) else plan]
        p=subprocess.run(command,capture_output=True,text=True,timeout=6)
        self.assertEqual(p.returncode,{'MATCH':0,'REVIEW':1,'HOLD':2}[status],p.stderr)
        self.assertFalse(p.stderr)
        r=json.loads(p.stdout)
        self.assertEqual(r['decision'],status)
        return r
    def test_identical_rates_do_not_establish_equivalence(self):
        r=self.invoke('marks','last','REVIEW')
        c=r['overall']
        self.assertEqual((c['grade_flips'],c['choice_changes'],c['gains'],c['losses']),(2,2,1,1))
        self.assertEqual(r['coverage']['status'],'covered')
    def test_both_wrong(self):
        r=self.invoke('before','after','REVIEW',None)
        self.assertEqual((r['overall']['grade_flips'],r['overall']['choice_only']),(0,1))
    def test_absent_in_both(self):
        self.assertEqual(self.invoke('truncated','truncated','MATCH',None)['coverage']['status'],'unchecked')
        r=self.invoke('truncated','truncated','HOLD')
        self.assertEqual(r['coverage']['absent_both'][0]['sample'],'gained')
        self.assertEqual((r['coverage']['paired_expected'],r['coverage']['expected'],r['overall']['paired']),(1,2,1))
    def test_one_sided(self):
        r=self.invoke('marks','truncated','HOLD')
        self.assertEqual(r['overall']['excluded'],1)
        self.assertEqual(r['coverage']['absent_both'],[])
    def test_foreign_identical_pair(self):
        r=self.invoke('in_order','in_order','HOLD')
        self.assertEqual(len(r['coverage']['unexpected']),2)
        self.assertEqual((r['coverage']['paired_expected'],r['overall']['paired']),(0,2))
    def test_intended_decline(self):
        self.assertEqual(self.invoke('in_order','reordered','MATCH','intended')['overall']['same'],2)
        self.assertEqual(self.invoke('in_order','swapped','REVIEW','intended')['overall']['losses'],2)
    def test_bad_plan(self):
        raw=data('planned').read_bytes()
        with tempfile.TemporaryDirectory() as tmp:
            file=Path(tmp)/'plan'
            for bad in (b'',b'[]',b'\xff',raw+raw,raw.replace(b'"epoch":1',b'"epoch":true'),
                        raw.replace(b'"epoch":1',b'"epoch":1,"epoch":1'),data('marks').read_bytes()):
                file.write_bytes(bad)
                self.assertEqual(self.invoke('marks','marks','HOLD',file)['coverage']['status'],'invalid')
    def test_plan_cannot_hide_bad_unkeyed_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            file=Path(tmp)/'extra'
            file.write_bytes(data('marks').read_bytes()+b'{}\n')
            p=subprocess.run([sys.executable,'-IB',here/'compare.py','--json',
                data('marks'),file,'--expected',data('planned')],capture_output=True,text=True,timeout=6)
            self.assertEqual(p.returncode,2)
            report=json.loads(p.stdout)
            self.assertEqual(report['coverage']['paired_expected'],2)
            self.assertEqual(report['coverage']['status'],'incomplete')

    def test_bad_rows_and_unexpected_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            file=Path(tmp)/'p'
            rows=[dict(sample=q,epoch=ep,scorer='mc',instance=i) for q,ep in
                  [('q01',1),('q02',1),('q01',2)] for i in ('strict','lenient')]
            file.write_text(''.join(json.dumps(x)+'\n' for x in rows))
            r=self.invoke('live','incomplete','HOLD',file)
            self.assertEqual(r['coverage']['status'],'incomplete')
            self.assertEqual(r['inputs']['rescored']['unkeyed_rows'],1)

if __name__=='__main__':
    unittest.main()
