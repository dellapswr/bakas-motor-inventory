import { Pool } from 'pg';

export function getDatabaseConfig(env = process.env) {
  const databaseUrl = env.DATABASE_URL?.trim();

  if (databaseUrl) {
    return { connectionString: databaseUrl };
  }

  return {};
}

export function createDatabasePool(env = process.env) {
  return new Pool(getDatabaseConfig(env));
}
