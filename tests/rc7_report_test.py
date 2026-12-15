"""Synthetic parser fixtures, not measurements."""
import tempfile
import unittest
from pathlib import Path
from rc7_report import parse, compare, report

class TestReport(unittest.TestCase):
    def test_telemetry(self):
        sample='*** Sampled system activity\nIntel energy model derived package power (CPUs+GT+SA): 5.25W\n'
        r=parse(sample+'Vector 0x76(HDEF): 125.00 interrupts/sec\nVector 0x76(HDEF): 110.00 interrupts/sec\nC6: 102.00%\n'+sample)
        self.assertEqual(r['invalid_C6'],1)
        self.assertEqual(r['missing_HDEF'],1)
        self.assertEqual(r['HDEF_visible']['mean'],235)
        with self.assertRaises(ValueError):
            parse(sample+'*** Sampled system activity\n')

    def test_comparison(self):
        with tempfile.TemporaryDirectory() as d:
            paths=[Path(d)/str(i) for i in range(6)]
            for i,p in enumerate(paths):
                p.mkdir()
                (p/'turbostat.txt').write_text('Avg_MHz PkgWatt\n730 '+str(6-i//3)+'\n')
            self.assertEqual(compare('RAPL_W',[paths[:3],paths[3:]])['delta_W'],-1)
            with self.assertRaises(ValueError):
                compare('RAPL_W',[paths[:3],paths[:3]])
            with self.assertRaises(ValueError):
                compare('model_W',[paths[:2],paths[2:]])
            with self.assertRaises(KeyError):
                compare('model_W',[paths[:3],paths[3:]])
if __name__=='__main__':
    unittest.main()
