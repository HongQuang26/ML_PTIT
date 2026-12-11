import hashlib
import json
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

import prepare_deploy as release


class ReleaseTest(unittest.TestCase):
    def test_verified_bundle_has_matching_manifest(self):
        with tempfile.TemporaryDirectory() as folder:
            destination = Path(folder)/'package'
            release.prepare(destinations=[destination])
            manifest = json.loads((destination/'artifacts/manifest.json').read_text())
            for name, expected in manifest.items():
                self.assertEqual(hashlib.sha256((destination/name).read_bytes()).hexdigest(), expected)
            self.assertIn('interval_mean_width', json.loads((destination/'artifacts/ames_market.json').read_text())['metrics'])

    def test_inconsistent_metadata_blocks_packaging(self):
        data = deepcopy(release.load_market(release.ROOT/'artifacts','ames'))
        data['cqr']['correction'] += 100.
        with tempfile.TemporaryDirectory() as folder, patch.object(release,'load_market',return_value=data):
            destination = Path(folder)/'package'
            with self.assertRaises(AssertionError):
                release.prepare(destinations=[destination])
            self.assertFalse(destination.exists())

    def test_corrupt_segment_metrics_are_rejected(self):
        data = deepcopy(release.load_market(release.ROOT/'artifacts','ames'))
        data['cqr']['segments'][0]['coverage'] = 0.
        with patch.object(release, 'load_market', return_value=data), self.assertRaises(AssertionError):
            release.validate_market(release.ROOT/'artifacts', 'ames')
