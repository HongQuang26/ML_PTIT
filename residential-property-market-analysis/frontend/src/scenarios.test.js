import {test} from 'node:test';
import assert from 'node:assert/strict';
import {applyPreset, comparePredictions} from './scenarios.js';

test('preset keeps market-specific location and year', () => {
  const form = {location:'98001', sale_year:2015, living_area:1800};
  const next = applyPreset(form,'compact');
  assert.equal(next.location,'98001');
  assert.equal(next.sale_year,2015);
  assert.equal(next.living_area,1000);
  assert.equal(form.living_area,1800);
  assert.strictEqual(applyPreset(form,'missing'),form);
});
test('comparison reports direction and handles zero references', () => {
  assert.deepEqual(comparePredictions({prediction:100},{prediction:125}),{difference:25,percent:.25});
  assert.deepEqual(comparePredictions({prediction:0},{prediction:20}),{difference:20,percent:null});
  assert.equal(comparePredictions(null,{prediction:20}),null);
});
