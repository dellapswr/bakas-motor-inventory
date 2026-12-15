import test from 'node:test';
import assert from 'node:assert/strict';
import { getDatabaseConfig } from '../src/database/pool.js';

test('database URL is used when configured', () => {
  const config = getDatabaseConfig({
    DATABASE_URL: 'postgres://app:password@localhost:5432/bakas_motor',
  });

  assert.deepEqual(config, {
    connectionString: 'postgres://app:password@localhost:5432/bakas_motor',
  });
});

test('database URL is ignored when empty and PG environment variables remain available', () => {
  const config = getDatabaseConfig({
    DATABASE_URL: ' ',
    PGHOST: 'localhost',
  });

  assert.deepEqual(config, {});
});
