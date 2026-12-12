import test from 'node:test';
import assert from 'node:assert/strict';
import { userPayloadSchema } from '../src/services/users/validator/schema.js';

test('user creation requires an explicit valid role', () => {
  const payload = {
    name: 'Sample User',
    username: 'sample_user',
    password: 'valid-test-password',
  };

  assert.equal(userPayloadSchema.validate(payload).error.details[0].path[0], 'role');
  assert.equal(userPayloadSchema.validate({ ...payload, role: 'owner' }).error, undefined);
  assert.equal(userPayloadSchema.validate({ ...payload, role: 'staff' }).error, undefined);
});
