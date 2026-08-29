import sqlite3 from 'sqlite3';
import { promisify } from 'util';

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

// Promisify functions
export const dbRun = promisify((sql: string, params: any, callback: any) => 
  db.run(sql, params, callback)
);
export const dbGet = promisify((sql: string, params: any, callback: any) => 
  db.get(sql, params, callback)
);
export const dbAll = promisify((sql: string, params: any, callback: any) => 
  db.all(sql, params, callback)
);

export const getDb = () => db;
