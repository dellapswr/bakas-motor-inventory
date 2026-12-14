export const shorthands = undefined;

export const up = (pgm) => {
  pgm.createTable('ai_chat_logs', {
    id: { type: 'SERIAL', primaryKey: true },
    user_id: {
      type: 'INTEGER',
      references: 'users',
      onDelete: 'SET NULL',
    },
    user_message: { type: 'TEXT', notNull: true },
    ai_reply: { type: 'TEXT', notNull: true },
    in_scope: { type: 'BOOLEAN', notNull: true, default: true },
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
  pgm.dropTable('ai_chat_logs');
};
