/**
 * House Monitor v1.0 データベーススキーマ定義
 * 基本設計: C3_データベーススキーマ設計書_v1.0.md
 */

// テーブル作成 SQL
export const CREATE_TABLES_SQL = `
-- テーブル 1: devices
CREATE TABLE IF NOT EXISTS devices (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  type TEXT NOT NULL CHECK(type IN ('light', 'air_conditioner', 'pc')),
  status TEXT NOT NULL DEFAULT 'unknown' CHECK(status IN ('on', 'off', 'unknown')),
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

-- テーブル 2: device_properties
CREATE TABLE IF NOT EXISTS device_properties (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  device_id TEXT NOT NULL,
  key TEXT NOT NULL,
  value TEXT NOT NULL,
  type TEXT NOT NULL CHECK(type IN ('string', 'number', 'boolean')),
  updated_at TEXT NOT NULL,
  FOREIGN KEY (device_id) REFERENCES devices(id) ON DELETE CASCADE,
  UNIQUE(device_id, key)
);

-- テーブル 3: commands
CREATE TABLE IF NOT EXISTS commands (
  id TEXT PRIMARY KEY,
  device_id TEXT NOT NULL,
  command TEXT NOT NULL,
  parameters TEXT,
  status TEXT NOT NULL DEFAULT 'sent' CHECK(status IN ('sent', 'success', 'failed')),
  sent_at TEXT NOT NULL,
  executed_at TEXT,
  FOREIGN KEY (device_id) REFERENCES devices(id) ON DELETE CASCADE
);

-- テーブル 4: ir_codes
CREATE TABLE IF NOT EXISTS ir_codes (
  id TEXT PRIMARY KEY,
  device_id TEXT NOT NULL,
  command TEXT NOT NULL,
  protocol TEXT NOT NULL,
  code TEXT NOT NULL,
  bits INTEGER NOT NULL,
  verified INTEGER DEFAULT 0,
  verified_at TEXT,
  FOREIGN KEY (device_id) REFERENCES devices(id) ON DELETE CASCADE,
  UNIQUE(device_id, command)
);

-- テーブル 5: settings
CREATE TABLE IF NOT EXISTS settings (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL,
  type TEXT NOT NULL CHECK(type IN ('string', 'number', 'boolean')),
  description TEXT,
  updated_at TEXT NOT NULL
);

-- インデックス: 頻繁にクエリされるカラムに作成
CREATE INDEX IF NOT EXISTS idx_commands_device_id ON commands(device_id);
CREATE INDEX IF NOT EXISTS idx_commands_sent_at ON commands(sent_at);
CREATE INDEX IF NOT EXISTS idx_device_properties_device_id ON device_properties(device_id);
CREATE INDEX IF NOT EXISTS idx_ir_codes_device_id ON ir_codes(device_id);
`;

// サンプルデータ挿入 SQL
export const INSERT_SAMPLE_DATA_SQL = `
-- デバイス 1: シーリングライト
INSERT OR IGNORE INTO devices (id, name, type, status, created_at, updated_at)
VALUES (
  'device-001',
  'シーリングライト',
  'light',
  'off',
  datetime('now'),
  datetime('now')
);

-- デバイス 2: エアコン
INSERT OR IGNORE INTO devices (id, name, type, status, created_at, updated_at)
VALUES (
  'device-002',
  'エアコン (Fujitsu ACXA75C17430)',
  'air_conditioner',
  'off',
  datetime('now'),
  datetime('now')
);

-- デバイス 3: PC
INSERT OR IGNORE INTO devices (id, name, type, status, created_at, updated_at)
VALUES (
  'device-003',
  'PC (Wake-on-LAN)',
  'pc',
  'off',
  datetime('now'),
  datetime('now')
);

-- デバイスプロパティ: シーリングライト
INSERT OR IGNORE INTO device_properties (device_id, key, value, type, updated_at)
VALUES 
  ('device-001', 'brightness', '100', 'number', datetime('now')),
  ('device-001', 'color_temperature', 'neutral', 'string', datetime('now'));

-- デバイスプロパティ: エアコン
INSERT OR IGNORE INTO device_properties (device_id, key, value, type, updated_at)
VALUES 
  ('device-002', 'temperature', '25', 'number', datetime('now')),
  ('device-002', 'mode', 'cool', 'string', datetime('now')),
  ('device-002', 'wind_speed', 'auto', 'string', datetime('now'));

-- デバイスプロパティ: PC
INSERT OR IGNORE INTO device_properties (device_id, key, value, type, updated_at)
VALUES 
  ('device-003', 'mac_address', '00:00:00:00:00:00', 'string', datetime('now')),
  ('device-003', 'ip_address', '192.168.1.100', 'string', datetime('now'));

-- システム設定
INSERT OR IGNORE INTO settings (key, value, type, description, updated_at)
VALUES 
  ('app_version', '1.0.0', 'string', 'アプリケーション版', datetime('now')),
  ('device_sync_interval', '5000', 'number', 'デバイス同期間隔 (ms)', datetime('now')),
  ('ir_carrier_frequency', '38', 'number', 'IR 周波数 (kHz)', datetime('now')),
  ('log_level', 'debug', 'string', 'ログレベル', datetime('now'));
`;