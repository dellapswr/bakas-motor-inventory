import Joi from 'joi';

const itemFields = {
  name: Joi.string().trim().min(1).max(150),
  category_name: Joi.string().trim().min(1).max(100),
  unit: Joi.string().trim().min(1).max(20),
  stock: Joi.number().integer().min(0),
  min_stock: Joi.number().integer().min(0),
  cost_price: Joi.number().min(0),
  selling_price: Joi.number().min(0),
};

export const createItemSchema = Joi.object({
  name: itemFields.name.required(),
  category_name: itemFields.category_name.required(),
  unit: itemFields.unit.default('Pcs'),
  stock: itemFields.stock.default(0),
  min_stock: itemFields.min_stock.default(5),
  cost_price: itemFields.cost_price.default(0),
  selling_price: itemFields.selling_price.default(0),
});

export const updateItemSchema = Joi.object({
  name: itemFields.name,
  category_name: itemFields.category_name,
  unit: itemFields.unit,
  stock: itemFields.stock,
  min_stock: itemFields.min_stock,
  cost_price: itemFields.cost_price,
  selling_price: itemFields.selling_price,
}).min(1);

export const itemQuerySchema = Joi.object({
  search: Joi.string().trim().allow('').max(150),
  category_id: Joi.number().integer().min(1),
});

export const itemIdSchema = Joi.object({
  id: Joi.number().integer().min(1).required(),
});
