import Joi from 'joi';

export const userPayloadSchema = Joi.object({
  name: Joi.string().min(1).max(100).required(),
  username: Joi.string().min(3).max(50).required(),
  password: Joi.string().min(6).required(),
  role: Joi.string().valid('owner', 'staff').required(),
});