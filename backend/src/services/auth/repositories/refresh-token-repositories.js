import { createHash } from 'node:crypto';
import { createDatabasePool } from '../../../database/pool.js';

const hashToken = (token) => createHash('sha256').update(token).digest('hex');

export class RefreshTokenRepositories {
  constructor(pool = createDatabasePool()) {
    this.pool = pool;
  }

  async store({ userId, token, expiresAt, familyId }) {
    await this.pool.query(
      `INSERT INTO refresh_tokens(user_id, token_hash, expires_at, family_id)
       VALUES($1, $2, $3, $4)`,
      [userId, hashToken(token), expiresAt, familyId],
    );
  }

  async rotate({ token, userId, familyId, replacementToken, replacementExpiresAt }) {
    const client = await this.pool.connect();
    let transactionStarted = false;
    try {
      await client.query('BEGIN');
      transactionStarted = true;
      await client.query(
        `SELECT id
         FROM refresh_tokens
         WHERE family_id = $1
         ORDER BY id
         FOR UPDATE`,
        [familyId],
      );
      const current = await client.query(
        `SELECT rt.user_id, rt.family_id, rt.revoked_at,
                rt.expires_at > CURRENT_TIMESTAMP AS is_valid,
                u.username, u.role
         FROM refresh_tokens rt
         JOIN users u ON u.id = rt.user_id
         WHERE rt.token_hash = $1 AND rt.user_id = $2 AND rt.family_id = $3
         FOR UPDATE OF rt`,
        [hashToken(token), userId, familyId],
      );

      const row = current.rows[0];
      if (!row) {
        await client.query('ROLLBACK');
        transactionStarted = false;
        return null;
      }

      if (row.revoked_at) {
        await client.query(
          `UPDATE refresh_tokens
           SET revoked_at = CURRENT_TIMESTAMP
           WHERE family_id = $1 AND revoked_at IS NULL`,
          [row.family_id],
        );
        await client.query('COMMIT');
        transactionStarted = false;
        return null;
      }

      if (!row.is_valid) {
        await client.query('ROLLBACK');
        transactionStarted = false;
        return null;
      }

      await client.query(
        `UPDATE refresh_tokens
         SET revoked_at = CURRENT_TIMESTAMP
         WHERE token_hash = $1`,
        [hashToken(token)],
      );
      await client.query(
        `INSERT INTO refresh_tokens(user_id, token_hash, expires_at, family_id)
         VALUES($1, $2, $3, $4)`,
        [row.user_id, hashToken(replacementToken), replacementExpiresAt, row.family_id],
      );
      await client.query('COMMIT');
      transactionStarted = false;

      return {
        id: row.user_id,
        username: row.username,
        role: row.role,
      };
    } catch (error) {
      if (transactionStarted) await client.query('ROLLBACK');
      throw error;
    } finally {
      client.release();
    }
  }

  async revoke(token) {
    await this.pool.query(
      `UPDATE refresh_tokens
       SET revoked_at = CURRENT_TIMESTAMP
       WHERE family_id = (
         SELECT family_id FROM refresh_tokens WHERE token_hash = $1
       ) AND revoked_at IS NULL`,
      [hashToken(token)],
    );
  }
}

export default new RefreshTokenRepositories();
