import { Router, Request, Response } from 'express';
import {
  getAllDevices,
  getDeviceById,
  getDeviceProperties,
  sendCommand
} from '../services/deviceService';
import {
  validateDeviceId,
  validateControlCommand
} from '../middleware/validation';

const router = Router();

/**
 * GET /api/devices
 * 全デバイスの一覧を返す
 */
router.get('/', async (_req: Request, res: Response): Promise<any> => {
  try {
    const devices = await getAllDevices();
    return res.status(200).json({
      success: true,
      data: devices,
      timestamp: new Date().toISOString()
    });
  } catch (err: any) {
    console.error('[ERROR] GET /api/devices:', err.message);
    res.status(500).json({
      success: false,
      error: 'Internal Server Error',
      message: 'Failed to retrieve devices',
      timestamp: new Date().toISOString()
    });
  }
});

/**
 * GET /api/devices/:id
 * 指定したデバイスの詳細情報を返す
 */
router.get('/:id', async (req: Request, res: Response): Promise<any> => {
  const { id } = req.params;

  // ID バリデーション
  const idValidation = validateDeviceId(id);
  if (!idValidation.isValid) {
    return res.status(400).json({
      success: false,
      error: 'Bad Request',
      message: 'Invalid device id',
      details: idValidation.errors,
      timestamp: new Date().toISOString()
    });
  }

  try {
    const device = await getDeviceById(id);
    if (!device) {
      return res.status(404).json({
        success: false,
        error: 'Not Found',
        message: `Device '${id}' not found`,
        timestamp: new Date().toISOString()
      });
    }

    // properties を取得
    const properties = await getDeviceProperties(id);
    const propertiesMap = new Map(properties.map((p: any) => [p.key, p.value]));

    return res.status(200).json({
      success: true,
      data: {
        ...device,
        properties: Object.fromEntries(propertiesMap)
      },
      timestamp: new Date().toISOString()
    });
  } catch (err: any) {
    console.error(`[ERROR] GET /api/devices/${id}:`, err.message);
    res.status(500).json({
      success: false,
      error: 'Internal Server Error',
      message: 'Failed to retrieve device',
      timestamp: new Date().toISOString()
    });
  }
});

/**
 * POST /api/devices/:id/control
 * デバイスへコマンドを送信
 */
router.post('/:id/control', async (req: Request, res: Response): Promise<any> => {
  const { id } = req.params;
  const body = req.body;

  // ID バリデーション
  const idValidation = validateDeviceId(id);
  if (!idValidation.isValid) {
    return res.status(400).json({
      success: false,
      error: 'Bad Request',
      message: 'Invalid device id',
      details: idValidation.errors,
      timestamp: new Date().toISOString()
    });
  }

  // リクエストボディバリデーション
  const bodyValidation = validateControlCommand(body);
  if (!bodyValidation.isValid) {
    return res.status(400).json({
      success: false,
      error: 'Bad Request',
      message: 'Invalid request body',
      details: bodyValidation.errors,
      timestamp: new Date().toISOString()
    });
  }

  try {
    // デバイス存在確認
    const device = await getDeviceById(id);
    if (!device) {
      return res.status(404).json({
        success: false,
        error: 'Not Found',
        message: `Device '${id}' not found`,
        timestamp: new Date().toISOString()
      });
    }

    // コマンド送信
    const result = await sendCommand(id, body.command, {
      value: body.value,
      delay: body.delay
    });

    return res.status(200).json({
      success: true,
      data: result,
      timestamp: new Date().toISOString()
    });
  } catch (err: any) {
    console.error(`[ERROR] POST /api/devices/${id}/control:`, err.message);
    res.status(500).json({
      success: false,
      error: 'Internal Server Error',
      message: 'Failed to send command',
      timestamp: new Date().toISOString()
    });
  }
});

export default router;