export const shorthands = undefined;

export const up = (pgm) => {
  pgm.createTable('transactions', {
    id: { type: 'SERIAL', primaryKey: true },
    user_id: {
      type: 'INTEGER',
      references: 'users',
      onDelete: 'SET NULL',
    },
    item_id: {
      type: 'INTEGER',
      references: 'items',
      onDelete: 'RESTRICT',
    },
    type: { type: 'VARCHAR(10)', notNull: true, check: "type IN ('IN', 'OUT')" },
    quantity: { type: 'INTEGER', notNull: true, check: 'quantity > 0' },
    total_cost: {
      type: 'NUMERIC(12,2)',
      notNull: true,
      check: 'total_cost >= 0',
    },
    transaction_date: {
      type: 'DATE',
      notNull: true,
      default: pgm.func('CURRENT_DATE'),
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
  pgm.dropTable('transactions');
};
