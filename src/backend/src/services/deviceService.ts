import { dbRun, dbGet, dbAll } from '../config/database';

// database.ts から db インスタンスを取得
import * as dbConfig from '../config/database';
Object.assign(module.exports, dbConfig);

/**
 * デバイスサービス
 * データベースとのやり取りを行う
 */

export interface Device {
  id: string;
  name: string;
  type: string;
  status: string;
  created_at: string;
  updated_at: string;
}

export interface DeviceProperty {
  key: string;
  value: string;
  type: string;
}

/**
 * 全デバイスを取得
 */
export async function getAllDevices(): Promise<Device[]> {
  try {
    const devices = await dbAll('SELECT * FROM devices ORDER BY created_at');
    return devices || [];
  } catch (err) {
    console.error('[ERROR] Failed to get all devices:', err);
    throw new Error('Failed to retrieve devices');
  }
}

/**
 * デバイスの詳細を取得
 */
export async function getDeviceById(deviceId: string): Promise<Device | null> {
  try {
    const device = await dbGet('SELECT * FROM devices WHERE id = ?', [deviceId]);
    return device || null;
  } catch (err) {
    console.error('[ERROR] Failed to get device by ID:', err);
    throw new Error('Failed to retrieve device');
  }
}

/**
 * デバイスのプロパティを取得
 */
export async function getDeviceProperties(deviceId: string): Promise<DeviceProperty[]> {
  try {
    const properties = await dbAll(
      'SELECT key, value, type FROM device_properties WHERE device_id = ?',
      [deviceId]
    );
    return properties || [];
  } catch (err) {
    console.error('[ERROR] Failed to get device properties:', err);
    throw new Error('Failed to retrieve device properties');
  }
}

/**
 * コマンドを送信（ログに記録）
 */
export const sendCommand = async (
  deviceId: string,
  command: string,
  parameters?: any
): Promise<any> => {
  try {
    const timestamp = new Date().toISOString();
    const sql = `
      INSERT INTO commands (device_id, command, parameters, status, timestamp)
      VALUES (?, ?, ?, 'pending', ?)
    `;
    const params = [
      deviceId,
      command,
      parameters ? JSON.stringify(parameters) : null,
      timestamp
    ];

    await dbRun(sql, params);

    // シンプルな実装：ID は後で取得せず、タイムスタンプで識別
    return {
      success: true,
      command_id: 'pending',  // 実際にはIDを取得できないため、pending とする
      device_id: deviceId,
      command,
      status: 'pending',
      timestamp
    };
  } catch (err) {
    console.error('[ERROR] sendCommand:', err);
    throw err;
  }
};

/**
 * デバイスの状態を更新
 */
export async function updateDeviceStatus(deviceId: string, status: string): Promise<void> {
  try {
    await dbRun(
      'UPDATE devices SET status = ?, updated_at = datetime("now") WHERE id = ?',
      [status, deviceId]
    );
  } catch (err) {
    console.error('[ERROR] Failed to update device status:', err);
    throw new Error('Failed to update device status');
  }
}

/**
 * デバイスのプロパティを更新
 */
export async function updateDeviceProperty(
  deviceId: string,
  key: string,
  value: string
): Promise<void> {
  try {
    await dbRun(
      `INSERT INTO device_properties (device_id, key, value, type, updated_at)
       VALUES (?, ?, ?, 'string', datetime('now'))
       ON CONFLICT(device_id, key) DO UPDATE SET value = excluded.value, updated_at = datetime('now')`,
      [deviceId, key, value]
    );
  } catch (err) {
    console.error('[ERROR] Failed to update device property:', err);
    throw new Error('Failed to update device property');
  }
}