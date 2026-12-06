export const shorthands = undefined;

export const up = (pgm) => {
  pgm.createTable('refresh_tokens', {
    id: { type: 'BIGSERIAL', primaryKey: true },
    user_id: {
      type: 'INTEGER',
      notNull: true,
      references: 'users',
      onDelete: 'CASCADE',
    },
    token_hash: { type: 'CHAR(64)', notNull: true, unique: true },
    expires_at: { type: 'TIMESTAMPTZ', notNull: true },
    created_at: {
      type: 'TIMESTAMPTZ',
      notNull: true,
      default: pgm.func('CURRENT_TIMESTAMP'),
    },
    revoked_at: { type: 'TIMESTAMPTZ' },
    family_id: { type: 'TEXT', notNull: true },
  });
  pgm.createIndex('refresh_tokens', 'user_id');
  pgm.createIndex('refresh_tokens', 'family_id');
};

export const down = (pgm) => {
  pgm.dropTable('refresh_tokens');
};
