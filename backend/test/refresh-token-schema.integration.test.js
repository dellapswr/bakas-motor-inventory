import 'dotenv/config';
import test from 'node:test';
import assert from 'node:assert/strict';
import { Pool } from 'pg';

const testDatabaseUrl = process.env.TEST_DATABASE_URL;

test('migrated test database has refresh-token and item-deletion safeguards', {
  skip: testDatabaseUrl ? false : 'Set TEST_DATABASE_URL to a dedicated migrated test database',
}, async () => {
  const databaseName = decodeURIComponent(new URL(testDatabaseUrl).pathname.slice(1));
  assert.match(
    databaseName,
    /(?:^|[_-])test(?:$|[_-])/i,
    'TEST_DATABASE_URL must point to a dedicated database with "test" in its name',
  );

  const pool = new Pool({ connectionString: testDatabaseUrl });
  try {
    const result = await pool.query(
      `SELECT column_name
       FROM information_schema.columns
       WHERE table_schema = 'public' AND table_name = 'refresh_tokens'`,
    );
    const columns = new Set(result.rows.map(({ column_name }) => column_name));

    for (const column of [
      'id',
      'user_id',
      'token_hash',
      'expires_at',
      'created_at',
      'revoked_at',
      'family_id',
    ]) {
      assert.ok(columns.has(column), `refresh_tokens is missing the ${column} column`);
    }

    const itemForeignKey = await pool.query(
      `SELECT confdeltype
       FROM pg_constraint
       WHERE conrelid = 'public.transactions'::regclass
         AND conname = 'transactions_item_id_fkey'`,
    );
    assert.equal(
      itemForeignKey.rows[0]?.confdeltype,
      'r',
      'transactions.item_id must use ON DELETE RESTRICT',
    );
  } finally {
    await pool.end();
  }
});
