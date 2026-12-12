import test from 'node:test';
import assert from 'node:assert/strict';
import jwt from 'jsonwebtoken';
import TokenManager from '../src/security/token-manager.js';

const accessSecret = 'test-access-secret-for-jwt-tests-32-bytes';
const refreshSecret = 'test-refresh-secret-for-jwt-tests-32-bytes';
const sessionId = '95d7fcf6-c1bc-4e16-bc46-d5de98f83de3';

test('access tokens include an expiry and are rejected after it', async () => {
  const originalSecret = process.env.ACCESS_TOKEN_KEY;
  const originalTtl = process.env.ACCESS_TOKEN_TTL;
  process.env.ACCESS_TOKEN_KEY = accessSecret;
  process.env.ACCESS_TOKEN_TTL = '1s';

  try {
    const token = TokenManager.generateAccessToken({ id: 1, role: 'owner' });
    const decoded = jwt.decode(token);
    assert.ok(decoded.exp > decoded.iat);
    assert.equal(decoded.sub, '1');
    assert.equal(decoded.username, undefined);
    assert.equal(decoded.iss, 'bakas-motor-backend');
    assert.equal(decoded.aud, 'bakas-motor-api');
    assert.equal(decoded.token_use, 'access');
    assert.equal(TokenManager.verifyAccessToken(token).id, 1);
    await new Promise((resolve) => setTimeout(resolve, 1100));
    assert.throws(
      () => TokenManager.verifyAccessToken(token),
      /Access token tidak valid/,
    );
  } finally {
    if (originalSecret === undefined) delete process.env.ACCESS_TOKEN_KEY;
    else process.env.ACCESS_TOKEN_KEY = originalSecret;
    if (originalTtl === undefined) delete process.env.ACCESS_TOKEN_TTL;
    else process.env.ACCESS_TOKEN_TTL = originalTtl;
  }
});

test('refresh tokens have expiry and unique identifiers', () => {
  const originalSecret = process.env.REFRESH_TOKEN_KEY;
  const originalTtl = process.env.REFRESH_TOKEN_TTL;
  process.env.REFRESH_TOKEN_KEY = refreshSecret;
  process.env.REFRESH_TOKEN_TTL = '7d';

  try {
    const first = TokenManager.generateRefreshToken({ id: 1, sid: sessionId });
    const second = TokenManager.generateRefreshToken({ id: 1, sid: sessionId });
    const decoded = jwt.decode(first);

    assert.notEqual(first, second);
    assert.ok(decoded.exp > decoded.iat);
    assert.equal(decoded.token_use, 'refresh');
    assert.equal(TokenManager.verifyRefreshToken(first).id, 1);
    assert.equal(TokenManager.verifyRefreshToken(first).sid, sessionId);
    assert.ok(TokenManager.getExpirationDate(first) instanceof Date);
  } finally {
    if (originalSecret === undefined) delete process.env.REFRESH_TOKEN_KEY;
    else process.env.REFRESH_TOKEN_KEY = originalSecret;
    if (originalTtl === undefined) delete process.env.REFRESH_TOKEN_TTL;
    else process.env.REFRESH_TOKEN_TTL = originalTtl;
  }
});

test('access and refresh tokens cannot be used interchangeably or signed with another algorithm', () => {
  const originalAccessSecret = process.env.ACCESS_TOKEN_KEY;
  const originalRefreshSecret = process.env.REFRESH_TOKEN_KEY;
  process.env.ACCESS_TOKEN_KEY = accessSecret;
  process.env.REFRESH_TOKEN_KEY = refreshSecret;

  try {
    const accessToken = TokenManager.generateAccessToken({ id: 1, role: 'owner' });
    const refreshToken = TokenManager.generateRefreshToken({ id: 1, sid: sessionId });
    const accessPayload = jwt.decode(accessToken);
    const alternateAlgorithmToken = jwt.sign(
      { sub: '1', role: 'owner', token_use: 'access' },
      accessSecret,
      {
        algorithm: 'HS512',
        audience: accessPayload.aud,
        expiresIn: '1h',
        issuer: accessPayload.iss,
      },
    );

    assert.throws(() => TokenManager.verifyAccessToken(refreshToken), /Access token tidak valid/);
    assert.throws(() => TokenManager.verifyRefreshToken(accessToken), /Refresh token tidak valid/);
    assert.throws(
      () => TokenManager.verifyAccessToken(alternateAlgorithmToken),
      /Access token tidak valid/,
    );
  } finally {
    if (originalAccessSecret === undefined) delete process.env.ACCESS_TOKEN_KEY;
    else process.env.ACCESS_TOKEN_KEY = originalAccessSecret;
    if (originalRefreshSecret === undefined) delete process.env.REFRESH_TOKEN_KEY;
    else process.env.REFRESH_TOKEN_KEY = originalRefreshSecret;
  }
});

test('JWT configuration requires distinct secrets of at least 32 bytes', () => {
  const originalAccessSecret = process.env.ACCESS_TOKEN_KEY;
  const originalRefreshSecret = process.env.REFRESH_TOKEN_KEY;
  const originalAccessTtl = process.env.ACCESS_TOKEN_TTL;
  const originalRefreshTtl = process.env.REFRESH_TOKEN_TTL;
  process.env.ACCESS_TOKEN_TTL = '15m';
  process.env.REFRESH_TOKEN_TTL = '7d';

  try {
    process.env.ACCESS_TOKEN_KEY = 'short';
    process.env.REFRESH_TOKEN_KEY = refreshSecret;
    assert.throws(TokenManager.assertConfiguration, /ACCESS_TOKEN_KEY must contain at least 32 bytes/);

    process.env.ACCESS_TOKEN_KEY = accessSecret;
    process.env.REFRESH_TOKEN_KEY = accessSecret;
    assert.throws(TokenManager.assertConfiguration, /must be different/);

    process.env.REFRESH_TOKEN_KEY = refreshSecret;
    assert.doesNotThrow(TokenManager.assertConfiguration);
  } finally {
    if (originalAccessSecret === undefined) delete process.env.ACCESS_TOKEN_KEY;
    else process.env.ACCESS_TOKEN_KEY = originalAccessSecret;
    if (originalRefreshSecret === undefined) delete process.env.REFRESH_TOKEN_KEY;
    else process.env.REFRESH_TOKEN_KEY = originalRefreshSecret;
    if (originalAccessTtl === undefined) delete process.env.ACCESS_TOKEN_TTL;
    else process.env.ACCESS_TOKEN_TTL = originalAccessTtl;
    if (originalRefreshTtl === undefined) delete process.env.REFRESH_TOKEN_TTL;
    else process.env.REFRESH_TOKEN_TTL = originalRefreshTtl;
  }
});
