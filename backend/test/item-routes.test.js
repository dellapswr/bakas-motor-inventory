import test from 'node:test';
import assert from 'node:assert/strict';
import express from 'express';
import itemRoutes from '../src/services/items/routes/index.js';
import ErrorHandler from '../src/middlewares/error.js';
import TokenManager from '../src/security/token-manager.js';

test('item DELETE rejects an invalid path ID before database access', async () => {
  const originalSecret = process.env.ACCESS_TOKEN_KEY;
  process.env.ACCESS_TOKEN_KEY = 'test-access-secret-for-jwt-tests-32-bytes';

  const app = express();
  app.use('/api/v1/items', itemRoutes);
  app.use(ErrorHandler);
  const server = app.listen(0);

  try {
    await new Promise((resolve) => server.once('listening', resolve));
    const response = await fetch(
      `http://127.0.0.1:${server.address().port}/api/v1/items/not-an-id`,
      {
        method: 'DELETE',
        headers: {
          Authorization: `Bearer ${TokenManager.generateAccessToken({ id: 1, role: 'owner' })}`,
        },
      },
    );

    assert.equal(response.status, 400);
    assert.equal((await response.json()).status, 'fail');
  } finally {
    await new Promise((resolve) => server.close(resolve));
    if (originalSecret === undefined) delete process.env.ACCESS_TOKEN_KEY;
    else process.env.ACCESS_TOKEN_KEY = originalSecret;
  }
});
