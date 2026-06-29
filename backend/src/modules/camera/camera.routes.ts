import { Router } from 'express';
import { cameraController } from './camera.controller';
import { authMiddleware } from '../../middleware/auth.middleware';
import { adminOnly } from '../../middleware/rbac.middleware';

const router = Router();

router.use(authMiddleware, adminOnly);

router.get('/status', cameraController.status);
router.post('/discover', cameraController.discover);
router.post('/select', cameraController.selectIp);

export default router;
