import test from 'node:test';
import assert from 'node:assert/strict';
import AiRepositories from '../src/services/ai/repositories/ai-repositories.js';
import { getRecommendations } from '../src/services/ai/controller/ai-controller.js';

test('AI requests include the configured internal key', async () => {
  const originalFetch = global.fetch;
  const originalInternalKey = process.env.AI_INTERNAL_KEY;
  const originalBaseUrl = process.env.AI_SERVICE_URL;
  const originalGetItemsWithHistory = AiRepositories.getItemsWithHistory;
  const originalCreateRecommendationLog = AiRepositories.createRecommendationLog;
  let fetchOptions;

  process.env.AI_INTERNAL_KEY = 'test-internal-key';
  process.env.AI_SERVICE_URL = 'http://localhost:8000';
  AiRepositories.getItemsWithHistory = async () => [{
    item_id: 1,
    name: 'Oli',
    raw_category: 'Oli',
    category: 'Oli',
    current_stock: 4,
    min_stock: 2,
    cost_price: 10,
    lead_time_days: 1,
    daily_outflow_history: Array(28).fill(0),
  }];
  AiRepositories.createRecommendationLog = async () => 1;
  global.fetch = async (_url, options) => {
    fetchOptions = options;
    return {
      ok: true,
      json: async () => ({
        recommendations: [{
          item_id: 1,
          name: 'Oli',
          predicted_demand_7d: 0,
          recommended_qty: 0,
          priority: 'rendah',
          explanation: null,
        }],
        model_version: 'test-model',
        fallback_used: false,
      }),
    };
  };

  try {
    const res = {
      statusCode: undefined,
      body: undefined,
      status(statusCode) {
        this.statusCode = statusCode;
        return this;
      },
      json(body) {
        this.body = body;
        return body;
      },
    };

    await getRecommendations({
      validated: { as_of_date: '2026-12-08' },
      user: { id: 1 },
    }, res, (error) => {
      throw error;
    });

    assert.equal(fetchOptions.headers['X-Internal-Key'], 'test-internal-key');
    assert.equal(fetchOptions.headers['Content-Type'], 'application/json');
    assert.equal(res.statusCode, 200);
  } finally {
    global.fetch = originalFetch;
    AiRepositories.getItemsWithHistory = originalGetItemsWithHistory;
    AiRepositories.createRecommendationLog = originalCreateRecommendationLog;
    if (originalInternalKey === undefined) delete process.env.AI_INTERNAL_KEY;
    else process.env.AI_INTERNAL_KEY = originalInternalKey;
    if (originalBaseUrl === undefined) delete process.env.AI_SERVICE_URL;
    else process.env.AI_SERVICE_URL = originalBaseUrl;
  }
});
