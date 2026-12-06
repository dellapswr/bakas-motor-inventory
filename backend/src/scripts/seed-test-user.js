import 'dotenv/config';
import bcrypt from 'bcrypt';
import { Pool } from 'pg';

const password = process.env.TEST_USER_PASSWORD;
if (!password) {
  throw new Error('TEST_USER_PASSWORD environment variable is required');
}

const pool = new Pool();

try {
  const passwordHash = await bcrypt.hash(password, 10);
  await pool.query(
    `INSERT INTO users(name, username, password_hash, role)
     VALUES('Test Staff', 'test_staff', $1, 'staff')
     ON CONFLICT (username) DO UPDATE
     SET name = EXCLUDED.name,
         password_hash = EXCLUDED.password_hash,
         role = EXCLUDED.role,
         updated_at = CURRENT_TIMESTAMP`,
    [passwordHash],
  );
  console.log('Test staff account seeded successfully (username: test_staff)');
} finally {
  await pool.end();
}
