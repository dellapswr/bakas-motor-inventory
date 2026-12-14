import AiRepositories from '../repositories/ai-repositories.js';
import ClientError from '../../../exceptions/client-error.js';
import response from '../../../utils/response.js';

const AI_BASE_URL = () => process.env.AI_SERVICE_URL || 'http://localhost:8000';
const AI_TIMEOUT_MS = () => Number(process.env.AI_SERVICE_TIMEOUT_MS || 40000);
const MODEL_VERSION_FALLBACK = 'local-average-28d';

class AiServiceError extends Error {
  constructor(message, statusCode = 503) {
    super(message);
    this.statusCode = statusCode;
  }
}

async function requestAi(path, payload) {
  const timeoutMs = AI_TIMEOUT_MS();
  if (!Number.isInteger(timeoutMs) || timeoutMs < 1) {
    throw new AiServiceError('AI_SERVICE_TIMEOUT_MS harus berupa bilangan positif');
  }

  let upstream;
  try {
    const headers = { 'Content-Type': 'application/json' };
    if (process.env.AI_INTERNAL_KEY) {
      headers['X-Internal-Key'] = process.env.AI_INTERNAL_KEY;
    }

    upstream = await fetch(new URL(path, AI_BASE_URL()), {
      method: 'POST',
      headers,
      body: JSON.stringify(payload),
      signal: AbortSignal.timeout(timeoutMs),
    });
  } catch (error) {
    throw new AiServiceError(
      error.name === 'TimeoutError'
        ? 'Layanan AI melebihi batas waktu'
        : 'Layanan AI tidak dapat dihubungi',
      error.name === 'TimeoutError' ? 504 : 503,
    );
  }

  let data;
  try {
    data = await upstream.json();
  } catch {
    throw new AiServiceError('Layanan AI mengirim respons yang tidak valid');
  }

  if (!upstream.ok) {
    const statusCode = [429, 503, 504].includes(upstream.status) ? upstream.status : 503;
    throw new AiServiceError('Permintaan ke layanan AI gagal', statusCode);
  }

  return data;
}

const isValidRecommendation = (recommendation) =>
  recommendation
  && Number.isInteger(recommendation.item_id)
  && typeof recommendation.name === 'string'
  && Number.isFinite(recommendation.predicted_demand_7d)
  && recommendation.predicted_demand_7d >= 0
  && Number.isInteger(recommendation.recommended_qty)
  && recommendation.recommended_qty >= 0
  && ['tinggi', 'sedang', 'rendah'].includes(recommendation.priority)
  && (recommendation.explanation === null || typeof recommendation.explanation === 'string');

function normalizeAiRecommendations(data, items) {
  if (
    !data
    || !Array.isArray(data.recommendations)
    || data.recommendations.length !== items.length
    || typeof data.model_version !== 'string'
    || typeof data.fallback_used !== 'boolean'
    || !data.recommendations.every(isValidRecommendation)
  ) {
    throw new AiServiceError('Layanan AI mengirim rekomendasi dengan format yang tidak valid');
  }

  const recommendationsById = new Map(
    data.recommendations.map((recommendation) => [recommendation.item_id, recommendation]),
  );
  if (recommendationsById.size !== items.length || items.some((item) => !recommendationsById.has(item.item_id))) {
    throw new AiServiceError('Layanan AI tidak mengembalikan rekomendasi untuk semua barang');
  }

  return {
    recommendations: items.map((item) => recommendationsById.get(item.item_id)),
    modelVersion: data.model_version,
    fallbackUsed: data.fallback_used,
  };
}

export function calculateFallbackRecommendations(items) {
  return items.map((item) => {
    const totalOutflow = item.daily_outflow_history.reduce((sum, quantity) => sum + quantity, 0);
    const predictedDemand = Math.round((totalOutflow / 4) * 100) / 100;
    const recommendedQty = Math.max(
      0,
      Math.ceil(predictedDemand + item.min_stock - item.current_stock),
    );
    const leadTimeDemand = (totalOutflow / item.daily_outflow_history.length) * item.lead_time_days;
    const priority = item.current_stock <= item.min_stock || item.current_stock < leadTimeDemand
      ? 'tinggi'
      : recommendedQty > 0
        ? 'sedang'
        : 'rendah';

    return {
      item_id: item.item_id,
      name: item.name,
      predicted_demand_7d: predictedDemand,
      recommended_qty: recommendedQty,
      priority,
      explanation: null,
    };
  });
}

function enrichRecommendation(recommendation, item) {
  const estimatedCost = Math.round(recommendation.recommended_qty * item.cost_price * 100) / 100;
  return {
    ...recommendation,
    category_name: item.raw_category,
    current_stock: item.current_stock,
    cost_price: item.cost_price,
    estimated_cost: estimatedCost,
  };
}

export const getRecommendations = async (req, res, next) => {
  try {
    const { as_of_date: asOfDate } = req.validated;
    const items = [];
    const batchSize = 200;

    for (let offset = 0; ; offset += batchSize) {
      const batch = await AiRepositories.getItemsWithHistory(asOfDate, batchSize, offset);
      items.push(...batch);
      if (batch.length < batchSize) break;
    }

    if (items.length === 0) {
      throw new ClientError('Belum ada barang untuk dibuatkan rekomendasi');
    }

    const recommendations = [];
    const modelVersions = new Set();
    let fallbackUsed = false;

    for (let offset = 0; offset < items.length; offset += batchSize) {
      const batch = items.slice(offset, offset + batchSize);
      try {
        const aiResult = await requestAi('/api/v1/ai/restock-recommendation', {
          as_of_date: asOfDate,
          items: batch.map((item) => ({
            item_id: item.item_id,
            name: item.name,
            category: item.category,
            current_stock: item.current_stock,
            min_stock: item.min_stock,
            lead_time_days: item.lead_time_days,
            daily_outflow_history: item.daily_outflow_history,
          })),
        });
        const normalized = normalizeAiRecommendations(aiResult, batch);
        recommendations.push(
          ...normalized.recommendations.map((recommendation, index) =>
            enrichRecommendation(recommendation, batch[index]),
          ),
        );
        modelVersions.add(normalized.modelVersion);
        fallbackUsed ||= normalized.fallbackUsed;
      } catch (error) {
        console.warn(`AI recommendation batch failed; using local fallback: ${error.message}`);
        fallbackUsed = true;
        modelVersions.add(MODEL_VERSION_FALLBACK);
        recommendations.push(
          ...calculateFallbackRecommendations(batch).map((recommendation, index) =>
            enrichRecommendation(recommendation, batch[index]),
          ),
        );
      }
    }

    const summary = {
      total_items_analyzed: recommendations.length,
      high_priority_count: recommendations.filter(({ priority }) => priority === 'tinggi').length,
      medium_priority_count: recommendations.filter(({ priority }) => priority === 'sedang').length,
      estimated_total_budget: Math.round(
        recommendations.reduce((sum, item) => sum + item.estimated_cost, 0) * 100,
      ) / 100,
    };
    const modelVersion = [...modelVersions].join(', ').slice(0, 100) || MODEL_VERSION_FALLBACK;
    const logId = await AiRepositories.createRecommendationLog({
      userId: req.user.id,
      asOfDate,
      recommendations,
      modelVersion,
      fallbackUsed,
    });

    return response(res, 200, 'Rekomendasi restock berhasil dihasilkan', {
      log_id: logId,
      as_of_date: asOfDate,
      model_version: modelVersion,
      fallback_used: fallbackUsed,
      summary,
      recommendations,
    });
  } catch (error) {
    return next(error);
  }
};

export const chat = async (req, res, next) => {
  const { message } = req.validated;
  let aiResult;
  try {
    aiResult = await requestAi('/api/v1/ai/chat', { message });
    if (typeof aiResult.reply !== 'string' || typeof aiResult.in_scope !== 'boolean') {
      throw new AiServiceError('Layanan AI mengirim respons chat dengan format yang tidak valid');
    }
  } catch (error) {
    const statusCode = [429, 504].includes(error.statusCode) ? error.statusCode : 503;
    const messageByStatus = {
      429: 'Kuota layanan AI sedang penuh. Coba lagi nanti.',
      504: 'Layanan AI melebihi batas waktu. Coba lagi nanti.',
      503: 'Layanan chatbot sedang tidak tersedia. Coba lagi nanti.',
    };
    return next(new ClientError(messageByStatus[statusCode], statusCode));
  }

  try {
    const logId = await AiRepositories.createChatLog({
      userId: req.user.id,
      message,
      reply: aiResult.reply,
      inScope: aiResult.in_scope,
    });
    return response(res, 200, 'Chat AI berhasil diproses', {
      log_id: logId,
      reply: aiResult.reply,
      in_scope: aiResult.in_scope,
    });
  } catch (error) {
    return next(error);
  }
};
