import { Router } from 'express';
import validate from '../../../middlewares/validate.js';
import validateParams from '../../../middlewares/validate-params.js';
import validateQuery from '../../../middlewares/validate-query.js';
import authenticateToken from '../../../middlewares/auth.js';
import {
  createItemSchema,
  itemIdSchema,
  itemQuerySchema,
  updateItemSchema,
} from '../validator/schema.js';
import {
  createItem,
  deleteItem,
  getItems,
  updateItem,
} from '../controller/item-controller.js';

const router = Router();
router.use(authenticateToken);
router.get('/', validateQuery(itemQuerySchema), getItems);
router.post('/', validate(createItemSchema), createItem);
router.put('/:id', validateParams(itemIdSchema), validate(updateItemSchema), updateItem);
router.delete('/:id', validateParams(itemIdSchema), deleteItem);

export default router;
