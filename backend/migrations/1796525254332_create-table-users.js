export const shorthands = undefined;

export const up = (pgm) => {
  pgm.createTable('users', {
    id: { type: 'SERIAL', primaryKey: true },
    name: { type: 'VARCHAR(100)', notNull: true },
    username: { type: 'VARCHAR(100)', notNull: true, unique: true },
    password_hash: { type: 'VARCHAR(255)', notNull: true },
    role: { type: 'VARCHAR(20)', notNull: true },
    created_at: {
      type: 'TIMESTAMP',
      notNull: true,
      default: pgm.func('CURRENT_TIMESTAMP'),
    },
    updated_at: {
      type: 'TIMESTAMP',
      notNull: true,
      default: pgm.func('CURRENT_TIMESTAMP'),
    },
  });
};

export const down = (pgm) => {
  pgm.dropTable('users');
};
