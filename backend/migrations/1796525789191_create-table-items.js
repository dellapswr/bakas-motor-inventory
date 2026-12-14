export const shorthands = undefined;

export const up = (pgm) => {
  pgm.createTable('items', {
    id: { type: 'SERIAL', primaryKey: true },
    name: { type: 'VARCHAR(150)', notNull: true },
    category_id: {
      type: 'INTEGER',
      references: 'categories',
      onDelete: 'RESTRICT',
    },
    unit: { type: 'VARCHAR(20)', notNull: true, default: "'Pcs'" },
    stock: { type: 'INTEGER', notNull: true, default: 0, check: 'stock >= 0' },
    min_stock: { type: 'INTEGER', notNull: true, default: 5, check: 'min_stock >= 0' },
    cost_price: {
      type: 'NUMERIC(12,2)',
      notNull: true,
      default: 0,
      check: 'cost_price >= 0',
    },
    selling_price: {
      type: 'NUMERIC(12,2)',
      notNull: true,
      default: 0,
      check: 'selling_price >= 0',
    },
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
  pgm.dropTable('items');
};
