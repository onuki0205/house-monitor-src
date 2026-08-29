import express, { Request, Response } from 'express';
import cors from 'cors';
import { initializeDatabase } from './utils/initialize-db';
import devicesRouter from './routes/devices';

const app = express();
const PORT = 3000;

// ミドルウェア
app.use(cors());
app.use(express.json());

// ヘルスチェック
app.get('/health', (_req: Request, res: Response) => {
  res.status(200).json({
    status: 'ok',
    timestamp: new Date().toISOString()
  });
});

// ルーター統合
app.use('/api/devices', devicesRouter);

// グローバルエラーハンドラー: 404 Not Found ← ← ← 追加
app.use((_req: Request, res: Response) => {
  res.status(404).json({
    success: false,
    error: 'Not Found',
    message: 'API endpoint not found',
    timestamp: new Date().toISOString()
  });
});

// グローバルエラーハンドラー: 未処理エラー ← ← ← 追加
app.use((err: any, _req: Request, res: Response, _next: any) => {
  console.error('[ERROR] Unhandled error:', err);
  res.status(500).json({
    success: false,
    error: 'Internal Server Error',
    message: err.message || 'An unexpected error occurred',
    timestamp: new Date().toISOString()
  });
});

const startServer = async () => {
  try {
    await initializeDatabase();
    app.listen(PORT, () => {
      console.log(`[INFO] Server running at http://localhost:${PORT}`);
    });
  } catch (err) {
    console.error('[ERROR] Failed to start server:', err);
    process.exit(1);
  }
};

startServer();