import { Router } from 'express';
import validate from '../../../middlewares/validate.js';
import { loginSchema, refreshTokenSchema, logoutSchema } from '../validator/schema.js';
import { login, refresh, logout } from '../controller/auth-controller.js';

const router = Router();
router.post('/login', validate(loginSchema), login);
router.post('/refresh', validate(refreshTokenSchema), refresh);
router.post('/logout', validate(logoutSchema), logout);

export default router;
