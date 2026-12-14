export const shorthands = undefined;

export const up = (pgm) => {
  pgm.createTable('ai_recommendation_logs', {
    id: { type: 'SERIAL', primaryKey: true },
    user_id: {
      type: 'INTEGER',
      references: 'users',
      onDelete: 'SET NULL',
    },
    as_of_date: { type: 'DATE', notNull: true },
    recommendations: { type: 'JSONB', notNull: true },
    model_version: { type: 'VARCHAR(100)', notNull: true },
    fallback_used: { type: 'BOOLEAN', notNull: true, default: false },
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
  pgm.dropTable('ai_recommendation_logs');
};
