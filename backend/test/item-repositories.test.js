import test from 'node:test';
import assert from 'node:assert/strict';
import { ItemRepositories } from '../src/services/items/repositories/item-repositories.js';

const makeRepository = ({ itemExists = true, hasTransactions = false } = {}) => {
  const calls = [];
  const client = {
    async query(sql) {
      const statement = sql.replace(/\s+/g, ' ').trim();
      calls.push(statement);

      if (statement.startsWith('SELECT id FROM items')) {
        return { rows: itemExists ? [{ id: 7 }] : [] };
      }
      if (statement.startsWith('SELECT 1 FROM transactions')) {
        return { rows: hasTransactions ? [{ '?column?': 1 }] : [] };
      }
      if (statement.startsWith('DELETE FROM items')) {
        return { rows: [{ id: 7 }] };
      }
      return { rows: [] };
    },
    release() {},
  };
  const repository = new ItemRepositories({
    connect: async () => client,
  });

  return { calls, repository };
};

test('item deletion is blocked when transaction history exists', async () => {
  const { calls, repository } = makeRepository({ hasTransactions: true });

  await assert.rejects(
    repository.delete(7),
    (error) => error.statusCode === 409,
  );

  assert.ok(calls.some((statement) => statement.includes('FOR UPDATE')));
  assert.equal(calls.at(-1), 'ROLLBACK');
  assert.equal(calls.some((statement) => statement.startsWith('DELETE FROM items')), false);
});

test('item deletion succeeds when no transaction history exists', async () => {
  const { calls, repository } = makeRepository();

  assert.deepEqual(await repository.delete(7), { id: 7 });

  assert.ok(calls.some((statement) => statement.includes('FOR UPDATE')));
  assert.ok(calls.some((statement) => statement.startsWith('DELETE FROM items')));
  assert.equal(calls.at(-1), 'COMMIT');
});

test('item deletion returns null when the item does not exist', async () => {
  const { calls, repository } = makeRepository({ itemExists: false });

  assert.equal(await repository.delete(404), null);

  assert.equal(calls.includes('SELECT 1 FROM transactions WHERE item_id = $1 LIMIT 1'), false);
  assert.equal(calls.at(-1), 'ROLLBACK');
});
