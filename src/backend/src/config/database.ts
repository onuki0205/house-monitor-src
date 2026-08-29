import sqlite3 from 'sqlite3';

const dbPath = process.env.DATABASE_PATH || './house-monitor.db';

let db: sqlite3.Database;

// データベース接続を Promise で待つ
export const initializeDbConnection = (): Promise<void> => {
  return new Promise((resolve, reject) => {
    db = new sqlite3.Database(dbPath, (err) => {
      if (err) {
        console.error('[ERROR] Database connection failed:', err);
        reject(err);
      } else {
        console.log(`[INFO] Database connected: ${dbPath}`);
        resolve();
      }
    });
  });
};

// Promise ラッパー
export const dbRun = (sql: string, params: any[] = []): Promise<void> => {
  return new Promise((resolve, reject) => {
    db.run(sql, params, function(err) {
      if (err) reject(err);
      else resolve();
    });
  });
};

export const dbGet = (sql: string, params: any[] = []): Promise<any> => {
  return new Promise((resolve, reject) => {
    db.get(sql, params, (err, row) => {
      if (err) reject(err);
      else resolve(row);
    });
  });
};

export const dbAll = (sql: string, params: any[] = []): Promise<any[]> => {
  return new Promise((resolve, reject) => {
    db.all(sql, params, (err, rows) => {
      if (err) reject(err);
      else resolve(rows || []);
    });
  });
};

export const getDb = () => db;