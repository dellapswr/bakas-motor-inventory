import { randomUUID } from 'node:crypto';
import jwt from 'jsonwebtoken';
import AuthenticationError from '../exceptions/authentication-error.js';
import InvariantError from '../exceptions/invariant-error.js';

const algorithm = 'HS256';
const issuer = 'bakas-motor-backend';
const accessAudience = 'bakas-motor-api';
const refreshAudience = 'bakas-motor-refresh';
const minimumSecretBytes = 32;
const sessionIdPattern = /^[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}$/i;

const getSecret = (environmentVariable) => {
  const secret = process.env[environmentVariable];
  if (!secret || Buffer.byteLength(secret, 'utf8') < minimumSecretBytes) {
    throw new Error(`${environmentVariable} must contain at least ${minimumSecretBytes} bytes`);
  }
  return secret;
};

const signOptions = (audience, expiresIn) => ({
  algorithm,
  audience,
  expiresIn,
  issuer,
});

const isUserId = (value) => Number.isSafeInteger(value) && value > 0;

const verifyToken = (token, environmentVariable, audience, tokenUse) => {
  const tokenLabel = tokenUse === 'access' ? 'Access' : 'Refresh';
  let payload;
  try {
    payload = jwt.verify(token, getSecret(environmentVariable), {
      algorithms: [algorithm],
      audience,
      issuer,
    });
  } catch {
    throw new AuthenticationError(`${tokenLabel} token tidak valid`);
  }

  if (!payload || typeof payload !== 'object' || payload.token_use !== tokenUse) {
    throw new AuthenticationError(`${tokenLabel} token tidak valid`);
  }

  if (typeof payload.sub !== 'string' || !/^[1-9]\d*$/.test(payload.sub)) {
    throw new AuthenticationError(`${tokenLabel} token tidak valid`);
  }
  const id = Number(payload.sub);
  if (!isUserId(id)) throw new AuthenticationError(`${tokenLabel} token tidak valid`);

  if (tokenUse === 'access' && !['owner', 'staff'].includes(payload.role)) {
    throw new AuthenticationError('Access token tidak valid');
  }

  if (tokenUse === 'refresh' && !sessionIdPattern.test(payload.sid || '')) {
    throw new AuthenticationError('Refresh token tidak valid');
  }

  return tokenUse === 'access'
    ? { id, role: payload.role }
    : { id, sid: payload.sid };
};

const TokenManager = {
  assertConfiguration: () => {
    const accessSecret = getSecret('ACCESS_TOKEN_KEY');
    const refreshSecret = getSecret('REFRESH_TOKEN_KEY');
    if (accessSecret === refreshSecret) {
      throw new Error('ACCESS_TOKEN_KEY and REFRESH_TOKEN_KEY must be different');
    }

    jwt.sign(
      { sub: 'configuration-check' },
      accessSecret,
      signOptions(accessAudience, process.env.ACCESS_TOKEN_TTL || '15m'),
    );
    jwt.sign(
      { sub: 'configuration-check' },
      refreshSecret,
      signOptions(refreshAudience, process.env.REFRESH_TOKEN_TTL || '7d'),
    );
  },
  generateAccessToken: ({ id, role }) => {
    if (!isUserId(id) || !['owner', 'staff'].includes(role)) {
      throw new InvariantError('Invalid access-token claims');
    }
    return jwt.sign(
      { sub: String(id), role, token_use: 'access' },
      getSecret('ACCESS_TOKEN_KEY'),
      signOptions(accessAudience, process.env.ACCESS_TOKEN_TTL || '15m'),
    );
  },
  generateRefreshToken: ({ id, sid }) => {
    if (!isUserId(id) || !sessionIdPattern.test(sid || '')) {
      throw new InvariantError('Invalid refresh-token claims');
    }
    return jwt.sign(
      { sub: String(id), sid, jti: randomUUID(), token_use: 'refresh' },
      getSecret('REFRESH_TOKEN_KEY'),
      signOptions(refreshAudience, process.env.REFRESH_TOKEN_TTL || '7d'),
    );
  },
  getExpirationDate: (token) => {
    const payload = jwt.decode(token);
    if (!payload || typeof payload !== 'object' || typeof payload.exp !== 'number') {
      throw new InvariantError('Token tidak memiliki waktu kedaluwarsa');
    }
    return new Date(payload.exp * 1000);
  },
  verifyRefreshToken: (refreshToken) => verifyToken(
    refreshToken,
    'REFRESH_TOKEN_KEY',
    refreshAudience,
    'refresh',
  ),
  verifyAccessToken: (accessToken) => verifyToken(
    accessToken,
    'ACCESS_TOKEN_KEY',
    accessAudience,
    'access',
  ),
};

export default TokenManager;
