import response from '../utils/response.js';
import { ClientError } from '../exceptions/index.js';

const ErrorHandler = (err, req, res, next) => {
  if (res.headersSent) return next(err);

  if (err.type === 'entity.parse.failed') {
    return response(res, 400, 'JSON request body tidak valid', null);
  }

  if (err instanceof ClientError) {
    return response(res, err.statusCode, err.message, null);
  }

  if (err.isJoi) {
    return response(res, 400, err.details?.[0]?.message || 'Input tidak valid', null);
  }

  console.error('Unhandled error:', err);
  return response(res, 500, 'Internal Server Error', null);
};

export default ErrorHandler;