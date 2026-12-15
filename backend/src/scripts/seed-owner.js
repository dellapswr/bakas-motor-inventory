import 'dotenv/config';
import bcrypt from 'bcrypt';
import { createDatabasePool } from '../database/pool.js';

const password = process.env.OWNER_PASSWORD;
if (!password) {
  throw new Error('OWNER_PASSWORD environment variable is required');
}

const pool = createDatabasePool();

try {
  const passwordHash = await bcrypt.hash(password, 10);
  await pool.query(
    `INSERT INTO users(name, username, password_hash, role)
     VALUES($1, $2, $3, 'owner')
     ON CONFLICT (username) DO UPDATE
     SET name = EXCLUDED.name,
         password_hash = EXCLUDED.password_hash,
         role = EXCLUDED.role,
         updated_at = CURRENT_TIMESTAMP`,
    ['Owner', 'owner_bakas', passwordHash],
  );
  console.log('Owner account seeded successfully (username: owner_bakas)');
} finally {
  await pool.end();
}
