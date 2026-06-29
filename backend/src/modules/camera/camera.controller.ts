import { Request, Response } from 'express';
import { aiServiceClient } from '../../integrations/ai-service/ai-service.client';
import { sendSuccess, sendError } from '../../shared/utils/response';
import { asyncHandler } from '../../middleware/errorHandler';

/**
 * Admin endpoints for managing the IP camera connection.
 *
 * The camera moves between networks but credentials don't change. These
 * endpoints let admins re-find the camera via ONVIF / subnet scan and pin
 * a specific IP if multiple cameras are present.
 *
 * All real work happens in the AI service — this controller is a thin auth
 * + RBAC proxy.
 */
export class CameraController {
  status = asyncHandler(async (_req: Request, res: Response) => {
    const data = await aiServiceClient.cameraConnectionStatus();
    return sendSuccess(res, data);
  });

  discover = asyncHandler(async (req: Request, res: Response) => {
    const skipCache = req.body?.skipCache === true || req.query?.skipCache === '1';
    const data = await aiServiceClient.cameraDiscover(skipCache);
    return sendSuccess(res, data, 'Discovery scan complete');
  });

  selectIp = asyncHandler(async (req: Request, res: Response) => {
    const ip = (req.body?.ip ?? '').toString().trim();
    if (!ip) {
      return sendError(res, 400, 'IP_REQUIRED', 'ip is required');
    }
    // Tiny sanity check — no need for full IP validation since the AI service
    // will fail RTSP validation if the IP can't actually be reached.
    if (!/^\d{1,3}(\.\d{1,3}){3}$/.test(ip)) {
      return sendError(res, 400, 'INVALID_IP', 'ip must be a dotted-quad IPv4 address');
    }
    const data = await aiServiceClient.cameraSelectIp(ip);
    return sendSuccess(res, data, `Camera bound to ${ip}`);
  });
}

export const cameraController = new CameraController();
