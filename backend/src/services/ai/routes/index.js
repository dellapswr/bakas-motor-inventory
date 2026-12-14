import { Router } from 'express';
import authenticateToken from '../../../middlewares/auth.js';
import validate from '../../../middlewares/validate.js';
import { recommendationSchema, chatSchema } from '../validator/schema.js';
import { getRecommendations, chat } from '../controller/ai-controller.js';

const router = Router();
router.use(authenticateToken);
router.post('/recommendations', validate(recommendationSchema), getRecommendations);
router.post('/chat', validate(chatSchema), chat);

export default router;
