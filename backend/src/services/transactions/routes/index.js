import { Router } from 'express';
import authenticateToken from '../../../middlewares/auth.js';
import validate from '../../../middlewares/validate.js';
import { transactionSchema } from '../validator/schema.js';
import { createTransactions, getTransactions } from '../controller/transaction-controller.js';

const router = Router();
router.use(authenticateToken);
router.post('/', validate(transactionSchema), createTransactions);
router.get('/', getTransactions);

export default router;
