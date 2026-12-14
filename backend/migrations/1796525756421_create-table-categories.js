export const shorthands = undefined;

export const up = (pgm) => {
  pgm.createTable('categories', {
    id: { type: 'SERIAL', primaryKey: true },
    name: { type: 'VARCHAR(100)', notNull: true, unique: true },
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
  pgm.dropTable('categories');
};
