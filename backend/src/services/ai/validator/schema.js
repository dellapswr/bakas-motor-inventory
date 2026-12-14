import Joi from 'joi';

export const recommendationSchema = Joi.object({
  as_of_date: Joi.string().isoDate().required(),
});

export const chatSchema = Joi.object({
  message: Joi.string().trim().min(1).max(500).required(),
});
