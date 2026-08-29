import express from 'express';
import cors from 'cors';
import dotenv from 'dotenv';
import { initializeDatabase } from './utils/initialize-db';

// 環境変数を読み込む
dotenv.config();

const app = express();
const PORT = process.env.PORT || 3000;
// データベース初期化
initializeDatabase().catch((err) => {
  console.error('[FATAL] Database initialization failed:', err);
  process.exit(1);
});

// ミドルウェア設定
app.use(cors());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// ヘルスチェックエンドポイント
app.get('/health', (_req, res) => {
  res.json({
    status: 'ok',
    timestamp: new Date().toISOString(),
    version: '1.0.0'
  });
});

// API ルートはここに追加（Phase C-05 で実装）
// app.use('/api/devices', devicesRouter);

// エラーハンドリングミドルウェア
app.use((err: any, _req: express.Request, res: express.Response, _next: express.NextFunction) => {
  console.error('Error:', err);
  res.status(err.status || 500).json({
    success: false,
    error: err.message || 'Internal Server Error',
    timestamp: new Date().toISOString()
  });
});

// サーバー起動
// データベース初期化後にサーバー起動
async function startServer() {
  try {
    await initializeDatabase();
    app.listen(PORT, () => {
      console.log(`[INFO] House Monitor API サーバー起動: http://localhost:${PORT}`);
      console.log(`[INFO] ヘルスチェック: http://localhost:${PORT}/health`);
    });
  } catch (err) {
    console.error('[FATAL] Initialization failed:', err);
    process.exit(1);
  }
}

startServer();

export default app;