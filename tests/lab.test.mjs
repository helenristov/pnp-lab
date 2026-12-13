import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {assignmentAt, bitString, evaluate, presets} from '../site/sat.mjs';

test('the paper and the website describe the same 12-dial lock with flipped labels', () => {
  const mask = '101001010010';
  const {n, clauses} = presets('shortcut');
  const path = new URL('../experiments/algebraic/results/lab.cnf', import.meta.url);
  const [header, ...rows] = readFileSync(path, 'utf8').trim().split(/\r?\n/);
  assert.equal(header, 'p cnf 12 16');
  const relabeled = rows.map(row => row.trim().split(/\s+/).map(Number).slice(0, -1));
  const flip = lit => mask[Math.abs(lit) - 1] === '1' ? -lit : lit;
  assert.deepEqual(relabeled, clauses.map(c => c.map(flip)));

  const keys = [];
  for (let i = 0; i < 2 ** n; i++) {
    const x = assignmentAt(n, i);
    const y = x.map((bit, j) => mask[j] === '1' ? !bit : bit);
    const result = evaluate(relabeled, x);
    assert.deepEqual(result, evaluate(clauses, y));
    if (result.every(Boolean)) keys.push([bitString(x), bitString(y)]);
  }
  assert.deepEqual(keys, [['010110101101', '111111111111']]);
});
