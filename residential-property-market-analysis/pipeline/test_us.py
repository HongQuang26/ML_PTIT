import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import duckdb
import us


class PipelineTests(unittest.TestCase):
    def test_original_data_flows_through_silver_and_warehouse(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(us,'LAKE',Path(tmp)):
            key='test-run'; market='ames'
            for stage in ('check','ingest','process','quality'):
                us.execute(stage,market,key)
            folder,latest=us.paths(market,key)
            state=json.loads((folder/'state.json').read_text())
            self.assertGreater(state['quality']['test_rows'],0)
            self.assertFalse(latest.exists())
            def fake_training(name):
                x,y,groups=us.original.load_data(name)
                self.assertEqual(len(x),len(y)); self.assertEqual(len(y),len(groups))
                metrics={'mae':1.,'rmse':2.,'r2':.9,'model':'test','rows':len(x),'fit_rows':100,'calibration_rows':20,'test_rows':20}
                (us.original.OUT/f'{name}_metrics.json').write_text(json.dumps(metrics))
                (us.original.OUT/f'{name}_model.joblib').write_bytes(b'test')
            with patch.object(us.original,'run',side_effect=fake_training), patch('cqr.run_cqr') as train_cqr:
                us.execute('train',market,key)
                train_cqr.assert_called_once()
            us.execute('warehouse',market,key)
            self.assertTrue(latest.exists())
            db=duckdb.connect(str(Path(tmp)/'us'/'warehouse'/'markets.duckdb'),read_only=True)
            self.assertEqual(db.execute('select market from runs').fetchall(),[('ames',)])
            self.assertGreater(db.execute('select count(*) from yearly_summary').fetchone()[0],0);db.close()
            us.execute('check',market,'unchanged-run')
            path,_=us.paths(market,'unchanged-run')
            self.assertTrue(json.loads((path/'state.json').read_text())['unchanged'])
            us.execute('ingest',market,'unchanged-run')
            self.assertFalse((path/'ingest.done').exists())

    def test_training_rejects_silver_modified_after_quality(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(us,'LAKE',Path(tmp)):
            for stage in ('check','ingest','process','quality'):
                us.execute(stage,'ames','tampered')
            folder,_=us.paths('ames','tampered')
            with (folder/'silver.parquet').open('ab') as file:
                file.write(b'changed')
            with patch.object(us.original,'run') as train, self.assertRaisesRegex(ValueError,'Silver'):
                us.execute('train','ames','tampered')
            train.assert_not_called()

    def test_rejects_changed_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(us,'LAKE',Path(tmp)), patch.object(us,'expected_hash',return_value='0'*64):
            with self.assertRaisesRegex(ValueError,'SHA256SUMS'):
                us.execute('check','king_county','changed')
            _,latest=us.paths('king_county','changed');self.assertFalse(latest.exists())

if __name__=='__main__':unittest.main()
