import { initializeDbConnection, getDb } from '../config/database';
import { CREATE_TABLES_SQL, INSERT_SAMPLE_DATA_SQL } from '../config/schema';

/**
 * データベースを初期化する
 */
export async function initializeDatabase(): Promise<void> {
  // まずデータベース接続を確立
  await initializeDbConnection();
  
  const db = getDb();
  
  return new Promise((resolve, reject) => {
    // テーブル作成
    db.exec(CREATE_TABLES_SQL, (err) => {
      if (err) {
        console.error('[ERROR] Failed to create tables:', err);
        reject(err);
        return;
      }

      console.log('[INFO] Tables created successfully');

      // サンプルデータ挿入
      db.exec(INSERT_SAMPLE_DATA_SQL, (err) => {
        if (err) {
          console.error('[ERROR] Failed to insert sample data:', err);
          reject(err);
          return;
        }

        console.log('[INFO] Sample data inserted successfully');
        console.log('[INFO] Database initialization completed');
        resolve();
      });
    });
  });
}