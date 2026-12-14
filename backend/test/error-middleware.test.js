import test from 'node:test';
import assert from 'node:assert/strict';
import express from 'express';
import ClientError from '../src/exceptions/client-error.js';
import ErrorHandler from '../src/middlewares/error.js';

const mockResponse = () => ({
  statusCode: undefined,
  body: undefined,
  status(statusCode) {
    this.statusCode = statusCode;
    return this;
  },
  json(body) {
    this.body = body;
    return this;
  },
});

test('unexpected errors return a generic 500 response', () => {
  const res = mockResponse();
  const originalError = console.error;
  console.error = () => {};
  try {
    ErrorHandler(new Error('database connection details'), {}, res, () => {});
  } finally {
    console.error = originalError;
  }

  assert.equal(res.statusCode, 500);
  assert.equal(res.body.message, 'Internal Server Error');
});

test('expected client errors preserve their status and message', () => {
  const res = mockResponse();
  ErrorHandler(new ClientError('Stok tidak mencukupi', 400), {}, res, () => {});

  assert.equal(res.statusCode, 400);
  assert.equal(res.body.message, 'Stok tidak mencukupi');
});

test('malformed JSON returns 400 without logging the request body', async () => {
  const app = express();
  app.use(express.json());
  app.use(ErrorHandler);
  const server = app.listen(0);
  const originalError = console.error;
  let wasLogged = false;
  console.error = () => {
    wasLogged = true;
  };

  try {
    await new Promise((resolve) => server.once('listening', resolve));
    const result = await fetch(`http://127.0.0.1:${server.address().port}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: '{"password":"do-not-log"',
    });
    const body = await result.json();

    assert.equal(result.status, 400);
    assert.equal(body.message, 'JSON request body tidak valid');
    assert.equal(wasLogged, false);
  } finally {
    console.error = originalError;
    await new Promise((resolve) => server.close(resolve));
  }
});
