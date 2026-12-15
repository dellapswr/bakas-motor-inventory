import { createDatabasePool } from '../../../database/pool.js';

const normalizeModelCategory = (category) => {
  const normalized = (category || '').toLowerCase();
  if (normalized.includes('oli') || normalized.includes('pelumas')) return 'Oli';
  if (normalized.includes('ban') || normalized.includes('velg')) return 'Ban';
  if (normalized.includes('aki') || normalized.includes('kelistrikan')) return 'Aki';
  if (normalized.includes('kampas') && normalized.includes('rem')) return 'Kampas Rem';
  if (normalized.includes('busi')) return 'Busi';
  if (normalized.includes('filter')) return 'Filter';
  if (normalized.includes('rantai') || normalized.includes('gir')) return 'Rantai dan Gir';
  if (normalized.includes('lampu')) return 'Lampu';
  if (normalized.includes('v-belt') || normalized.includes('roller')) return 'V-Belt dan Roller';
  return 'Lainnya';
};

class AiRepositories {
  constructor(pool = createDatabasePool()) {
    this.pool = pool;
  }

  async getItemsWithHistory(asOfDate, limit = 200, offset = 0) {
    const result = await this.pool.query(
      `WITH date_series AS (
         SELECT generate_series(
           CAST($1 AS DATE) - INTERVAL '27 days',
           CAST($1 AS DATE),
           INTERVAL '1 day'
         )::date AS day
       ),
       daily_outflow AS (
         SELECT t.item_id, t.transaction_date::date AS day, SUM(t.quantity) AS quantity
         FROM transactions t
         WHERE t.type = 'OUT'
           AND t.transaction_date >= CAST($1 AS DATE) - INTERVAL '27 days'
           AND t.transaction_date < CAST($1 AS DATE) + INTERVAL '1 day'
         GROUP BY t.item_id, t.transaction_date::date
       )
       SELECT i.id AS item_id,
              i.name,
              c.name AS raw_category,
              i.stock AS current_stock,
              i.min_stock,
              i.cost_price,
              1 AS lead_time_days,
              COALESCE(
                jsonb_agg(COALESCE(o.quantity, 0) ORDER BY ds.day),
                '[]'::jsonb
              ) AS daily_outflow_history
       FROM items i
       JOIN categories c ON c.id = i.category_id
       CROSS JOIN date_series ds
       LEFT JOIN daily_outflow o ON o.item_id = i.id AND o.day = ds.day
       GROUP BY i.id, i.name, c.name, i.stock, i.min_stock, i.cost_price
       ORDER BY i.id
       LIMIT $2 OFFSET $3`,
      [asOfDate, limit, offset],
    );

    return result.rows.map((row) => ({
      item_id: row.item_id,
      name: row.name,
      raw_category: row.raw_category,
      category: normalizeModelCategory(row.raw_category),
      current_stock: Number(row.current_stock),
      min_stock: Number(row.min_stock),
      lead_time_days: Number(row.lead_time_days),
      cost_price: Number(row.cost_price),
      daily_outflow_history: row.daily_outflow_history.map(Number),
    }));
  }

  async createRecommendationLog({ userId, asOfDate, recommendations, modelVersion, fallbackUsed }) {
    const result = await this.pool.query(
      `INSERT INTO ai_recommendation_logs
       (user_id, as_of_date, recommendations, model_version, fallback_used)
       VALUES($1, $2, $3, $4, $5) RETURNING id`,
      [userId, asOfDate, JSON.stringify(recommendations), modelVersion, fallbackUsed],
    );
    return result.rows[0].id;
  }

  async createChatLog({ userId, message, reply, inScope }) {
    const result = await this.pool.query(
      `INSERT INTO ai_chat_logs(user_id, user_message, ai_reply, in_scope)
       VALUES($1, $2, $3, $4) RETURNING id`,
      [userId, message, reply, inScope],
    );
    return result.rows[0].id;
  }
}

export default new AiRepositories();