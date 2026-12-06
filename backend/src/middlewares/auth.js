import TokenManager from '../security/token-manager.js';
import response from '../utils/response.js';

async function authenticateToken(req, res, next) {
  const authorization = req.headers.authorization;
  if (authorization && authorization.startsWith('Bearer ')) {
    try {
      const user = await TokenManager.verifyAccessToken(authorization.slice(7));
      req.user = user;
      return next();
    } catch (error) {
      return response(res, 401, 'Unauthorized', null);
    }
  }

  return response(res, 401, 'Unauthorized', null);
}

export default authenticateToken;