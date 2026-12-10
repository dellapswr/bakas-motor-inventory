import test from 'node:test';
import assert from 'node:assert/strict';
import { RefreshTokenRepositories } from '../src/services/auth/repositories/refresh-token-repositories.js';

test('refresh-token storage persists a hash rather than the raw token', async () => {
  let insertedValues;
  const repository = new RefreshTokenRepositories({
    query: async (sql, values) => {
      assert.match(sql, /INSERT INTO refresh_tokens/);
      insertedValues = values;
      return { rows: [] };
    },
  });
  const rawToken = 'refresh-token-value';

  await repository.store({
    userId: 7,
    token: rawToken,
    expiresAt: new Date('2027-01-01T00:00:00.000Z'),
    familyId: 'session-1',
  });

  assert.equal(insertedValues[0], 7);
  assert.match(insertedValues[1], /^[a-f0-9]{64}$/);
  assert.notEqual(insertedValues[1], rawToken);
  assert.equal(insertedValues[3], 'session-1');
});

test('refresh-token rotation revokes the old token and inserts its replacement atomically', async () => {
  const calls = [];
  const client = {
    async query(sql, values) {
      calls.push({ sql, values });
      if (sql.includes('SELECT rt.user_id')) {
        return {
          rows: [{
            user_id: 7,
            family_id: 'session-1',
            revoked_at: null,
            is_valid: true,
            username: 'staff',
            role: 'staff',
          }],
        };
      }
      return { rows: [] };
    },
    release() {},
  };
  const repository = new RefreshTokenRepositories({
    connect: async () => client,
  });

  const user = await repository.rotate({
    token: 'old-refresh-token',
    userId: 7,
    familyId: 'session-1',
    replacementToken: 'new-refresh-token',
    replacementExpiresAt: new Date('2027-01-01T00:00:00.000Z'),
  });

  assert.deepEqual(user, { id: 7, username: 'staff', role: 'staff' });
  assert.equal(calls[0].sql, 'BEGIN');
  assert.ok(calls.some(({ sql }) => sql.includes('UPDATE refresh_tokens')));
  const inserted = calls.find(({ sql }) => sql.includes('INSERT INTO refresh_tokens'));
  assert.match(inserted.values[1], /^[a-f0-9]{64}$/);
  assert.equal(inserted.values[3], 'session-1');
  assert.equal(calls.at(-1).sql, 'COMMIT');
});

test('expired refresh tokens cannot be rotated', async () => {
  const calls = [];
  const client = {
    async query(sql) {
      calls.push(sql);
      if (sql.includes('SELECT rt.user_id')) {
        return {
          rows: [{
            user_id: 7,
            family_id: 'session-1',
            revoked_at: null,
            is_valid: false,
            username: 'staff',
            role: 'staff',
          }],
        };
      }
      return { rows: [] };
    },
    release() {},
  };
  const repository = new RefreshTokenRepositories({
    connect: async () => client,
  });

  const user = await repository.rotate({
    token: 'expired-refresh-token',
    userId: 7,
    familyId: 'session-1',
    replacementToken: 'replacement-token',
    replacementExpiresAt: new Date('2027-01-01T00:00:00.000Z'),
  });

  assert.equal(user, null);
  assert.equal(calls.at(-1), 'ROLLBACK');
  assert.equal(calls.some((sql) => sql.includes('INSERT INTO refresh_tokens')), false);
});

test('reusing a revoked refresh token revokes the active tokens in its family', async () => {
  const calls = [];
  const client = {
    async query(sql, values) {
      calls.push({ sql, values });
      if (sql.includes('SELECT rt.user_id')) {
        return {
          rows: [{
            user_id: 7,
            family_id: 'session-1',
            revoked_at: new Date(),
            is_valid: false,
            username: 'staff',
            role: 'staff',
          }],
        };
      }
      return { rows: [] };
    },
    release() {},
  };
  const repository = new RefreshTokenRepositories({
    connect: async () => client,
  });

  const user = await repository.rotate({
    token: 'replayed-refresh-token',
    userId: 7,
    familyId: 'session-1',
    replacementToken: 'replacement-token',
    replacementExpiresAt: new Date('2027-01-01T00:00:00.000Z'),
  });

  assert.equal(user, null);
  const familyRevocation = calls.find(({ sql }) => sql.includes('WHERE family_id = $1'));
  assert.equal(familyRevocation.values[0], 'session-1');
  assert.equal(calls.at(-1).sql, 'COMMIT');
  assert.equal(calls.some(({ sql }) => sql.includes('INSERT INTO refresh_tokens')), false);
});

test('logout revokes the hashed token without storing its raw value', async () => {
  let revokedValues;
  const repository = new RefreshTokenRepositories({
    query: async (sql, values) => {
      assert.match(sql, /UPDATE refresh_tokens/);
      assert.match(sql, /family_id = \(/);
      revokedValues = values;
      return { rows: [] };
    },
  });
  const rawToken = 'logout-refresh-token';

  await repository.revoke(rawToken);

  assert.match(revokedValues[0], /^[a-f0-9]{64}$/);
  assert.notEqual(revokedValues[0], rawToken);
});
