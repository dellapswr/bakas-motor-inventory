import { createDatabasePool } from '../../../database/pool.js';
import bcrypt from 'bcrypt';

class UserRepositories {
  constructor() {
    this.pool = createDatabasePool();
  }

  async verifyNewUsername(username) {
    const query = {
      text: 'SELECT username FROM users WHERE username = $1',
      values: [username],
    };

    const result = await this.pool.query(query);

    return result.rows.length > 0;
  }

  async createUser({ name, username, password, role }) {
    const hashedPassword = await bcrypt.hash(password, 10);
    const query = {
      text: `INSERT INTO users(name, username, password_hash, role)
             VALUES($1, $2, $3, $4)
             RETURNING id, name, username, role, created_at, updated_at`,
      values: [name, username, hashedPassword, role],
    };

    const result = await this.pool.query(query);
    return result.rows[0];
  }

  async getUserById(id) {
    const query = {
      text: 'SELECT id, name, username, role, created_at, updated_at FROM users WHERE id = $1',
      values: [id],
    };

    const result = await this.pool.query(query);

    return result.rows[0];
  }

  async verifyUserCredential(username, password) {
    const query = {
      text: 'SELECT id, name, username, role, password_hash FROM users WHERE username = $1',
      values: [username],
    };

    const result = await this.pool.query(query);

    if (!result.rows.length) {
      return null;
    }

    const { password_hash: hashedPassword } = result.rows[0];
    const isPasswordMatch = await bcrypt.compare(password, hashedPassword);

    if (!isPasswordMatch) {
      return null;
    }

    return result.rows[0];
  }
}

export default new UserRepositories();

