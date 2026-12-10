import test from 'node:test';
import assert from 'node:assert/strict';
import express from 'express';
import authRoutes from '../src/services/auth/routes/index.js';
import userRoutes from '../src/services/users/routes/index.js';
import ErrorHandler from '../src/middlewares/error.js';
import TokenManager from '../src/security/token-manager.js';

test('user routes reject anonymous and staff requests before handlers run', async () => {
  const originalSecret = process.env.ACCESS_TOKEN_KEY;
  const originalRefreshSecret = process.env.REFRESH_TOKEN_KEY;
  process.env.ACCESS_TOKEN_KEY = 'test-access-secret-for-jwt-tests-32-bytes';
  process.env.REFRESH_TOKEN_KEY = 'test-refresh-secret-for-jwt-tests-32-bytes';

  const app = express();
  app.use(express.json());
  app.use('/api/v1/auth', authRoutes);
  app.use('/api/v1', userRoutes);
  app.use(ErrorHandler);
  const server = app.listen(0);

  try {
    await new Promise((resolve) => server.once('listening', resolve));
    const url = `http://127.0.0.1:${server.address().port}/api/v1/users`;
    const anonymous = await fetch(url);
    assert.equal(anonymous.status, 401);

    const invalidRefresh = await fetch(`${new URL(url).origin}/api/v1/auth/refresh`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh_token: 'not-a-valid-token' }),
    });
    assert.equal(invalidRefresh.status, 401);

    const staffToken = TokenManager.generateAccessToken({ id: 2, role: 'staff' });
    const staffRead = await fetch(`${url}/1`, {
      headers: { Authorization: `Bearer ${staffToken}` },
    });
    assert.equal(staffRead.status, 403);

    const staffCreate = await fetch(url, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${staffToken}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        name: 'Blocked User',
        username: 'blocked_test_user',
        password: 'valid-test-password',
        role: 'staff',
      }),
    });
    assert.equal(staffCreate.status, 403);

    const ownerToken = TokenManager.generateAccessToken({ id: 1, role: 'owner' });
    const ownerValidation = await fetch(url, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${ownerToken}`,
        'Content-Type': 'application/json',
      },
      body: '{}',
    });
    assert.equal(ownerValidation.status, 400);
  } finally {
    await new Promise((resolve) => server.close(resolve));
    if (originalSecret === undefined) delete process.env.ACCESS_TOKEN_KEY;
    else process.env.ACCESS_TOKEN_KEY = originalSecret;
    if (originalRefreshSecret === undefined) delete process.env.REFRESH_TOKEN_KEY;
    else process.env.REFRESH_TOKEN_KEY = originalRefreshSecret;
  }
});
