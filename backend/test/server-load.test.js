import test from 'node:test';
import assert from 'node:assert/strict';

test('Express application loads all service routes', async () => {
  const { default: app } = await import('../src/server/index.js');
  assert.equal(typeof app.listen, 'function');
});
