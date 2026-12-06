import { Router } from 'express';
import authRoutes from '../services/auth/routes/index.js';
import itemRoutes from '../services/items/routes/index.js';
import transactionRoutes from '../services/transactions/routes/index.js';
import aiRoutes from '../services/ai/routes/index.js';
import userRoutes from '../services/users/routes/index.js';

const router = Router();

router.use('/api/v1/auth', authRoutes);
router.use('/api/v1/items', itemRoutes);
router.use('/api/v1/transactions', transactionRoutes);
router.use('/api/v1/ai', aiRoutes);
router.use('/api/v1', userRoutes);

export default router;