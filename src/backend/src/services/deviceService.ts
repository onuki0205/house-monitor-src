import { dbAll, dbGet, dbRun } from '../config/database';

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
export async function sendCommand(
  deviceId: string,
  command: string,
  parameters?: Record<string, any>
): Promise<{ success: boolean; command_id: string }> {
  try {
    const commandId = `cmd-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
    
    await dbRun(
      `INSERT INTO commands (id, device_id, command, parameters, status, sent_at)
       VALUES (?, ?, ?, ?, 'sent', datetime('now'))`,
      [
        commandId,
        deviceId,
        command,
        parameters ? JSON.stringify(parameters) : null
      ]
    );

    return { success: true, command_id: commandId };
  } catch (err) {
    console.error('[ERROR] Failed to send command:', err);
    throw new Error('Failed to send command');
  }
}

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