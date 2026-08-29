import { Router, Request, Response } from 'express';
import {
  getAllDevices,
  getDeviceById,
  getDeviceProperties,
  sendCommand,
  updateDeviceStatus
} from '../services/deviceService';

const router = Router();

/**
 * GET /api/devices
 * デバイス一覧を取得
 */
router.get('/', async (_req: Request, res: Response): Promise<any> => {
  try {
    const devices = await getAllDevices();

    res.json({
      success: true,
      data: devices,
      timestamp: new Date().toISOString()
    });
  } catch (err: any) {
    console.error('[ERROR] GET /api/devices:', err.message);
    res.status(500).json({
      success: false,
      error: 'Internal Server Error',
      message: err.message || 'Failed to retrieve devices',
      timestamp: new Date().toISOString()
    });
  }
});

/**
 * GET /api/devices/:id
 * デバイス詳細を取得
 */
router.get('/:id', async (req: Request, res: Response): Promise<any> => {
  const { id } = req.params;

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

    // デバイスのプロパティも取得
    const properties = await getDeviceProperties(id);
    const propertiesMap: Record<string, any> = {};
    properties.forEach((prop) => {
      propertiesMap[prop.key] = prop.value;
    });

    res.json({
      success: true,
      data: {
        ...device,
        properties: propertiesMap
      },
      timestamp: new Date().toISOString()
    });
  } catch (err: any) {
    console.error(`[ERROR] GET /api/devices/${id}:`, err.message);
    res.status(500).json({
      success: false,
      error: 'Internal Server Error',
      message: err.message || 'Failed to retrieve device',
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
  const { command, value } = req.body;

  try {
    // バリデーション
    if (!command) {
      return res.status(400).json({
        success: false,
        error: 'Bad Request',
        message: 'Missing required field: command',
        timestamp: new Date().toISOString()
      });
    }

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
    const parameters = value ? { value } : {};
    const result = await sendCommand(id, command, parameters);

    // デバイス状態を更新（例：on コマンド → status を 'on' に）
    if (command === 'on' || command === 'off') {
      await updateDeviceStatus(id, command);
    }

    res.json({
      success: true,
      data: {
        device_id: id,
        command,
        ...(value && { value }),
        command_id: result.command_id,
        status: 'sent',
        timestamp: new Date().toISOString()
      },
      timestamp: new Date().toISOString()
    });
  } catch (err: any) {
    console.error(`[ERROR] POST /api/devices/${id}/control:`, err.message);
    res.status(500).json({
      success: false,
      error: 'Internal Server Error',
      message: err.message || 'Failed to send command',
      timestamp: new Date().toISOString()
    });
  }
});

export default router;