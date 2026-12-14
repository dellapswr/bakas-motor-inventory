import Joi from 'joi';

export const transactionSchema = Joi.object({
  transaction_date: Joi.string().isoDate().required(),
  type: Joi.string().valid('IN', 'OUT').required(),
  items: Joi.array().items(Joi.object({
    item_id: Joi.number().integer().min(1).required(),
    quantity: Joi.number().integer().min(1).required(),
    total_cost: Joi.number().min(0),
  }).required()).min(1).required(),
}).custom((value, helpers) => {
  if (value.type === 'IN') {
    const invalid = value.items.some((item) => item.total_cost === undefined);
    if (invalid) return helpers.error('any.invalid');
  }
  return value;
}).messages({ 'any.invalid': 'total_cost wajib diisi untuk transaksi barang masuk (IN)' });
