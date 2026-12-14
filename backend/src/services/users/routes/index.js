import { Router } from 'express';
import { createUser, getUserById } from '../controller/user-controller.js';
import validate from '../../../middlewares/validate.js';
import { userPayloadSchema } from '../validator/schema.js';
import authenticateToken from '../../../middlewares/auth.js';
import AuthorizationError from '../../../exceptions/authorization-error.js';

const router = Router();

const authorizeOwner = (req, res, next) => {
  if (req.user.role !== 'owner') {
    return next(new AuthorizationError('Akses hanya untuk owner'));
  }
  return next();
};

router.use(authenticateToken, authorizeOwner);
router.post('/users', validate(userPayloadSchema), createUser);
router.get('/users/:id', getUserById);

export default router;