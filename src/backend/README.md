# House Monitor Backend API

ハウスモニター v1.0 のバックエンド API サーバー

## 技術スタック

- **言語**: TypeScript 5.0
- **フレームワーク**: Express.js 4.18
- **データベース**: SQLite 3
- **実行環境**: Node.js 18+

## セットアップ

### 依存パッケージのインストール

```bash
npm install
```

### 開発サーバーの起動

```bash
npm run dev
```

ブラウザで `http://localhost:3000/health` にアクセスして確認

### ビルド

```bash
npm run build
```

### 本番環境での起動

```bash
npm start
```

## ディレクトリ構造
```text
src/
├── index.ts # メインアプリケーション
├── routes/ # ルーター定義
├── models/ # データモデル
├── services/ # ビジネスロジック
├── middleware/ # カスタムミドルウェア
├── utils/ # ユーティリティ関数
└── config/ # 設定ファイル
tests/ # テストファイル
migrations/ # データベースマイグレーション
dist/ # コンパイル済み JavaScript（ビルド時に生成）
```

## 実装フェーズ

- **C-01**: バックエンド初期化 ✅ (現在)
- **C-02**: TypeScript 環境構築 (次)
- **C-03**: データベーススキーマ設計
- **C-04**: Express メインアプリケーション
- **C-05**: デバイスAPIエンドポイント
- **C-06**: 制御APIエンドポイント
- **C-07**: エラーハンドリング実装

## API ドキュメント

詳細は `../../../基本設計/C2_REST_API仕様書_v1.0.md` を参照

## 参考資料

- [Express.js 公式ドキュメント](https://expressjs.com/)
- [TypeScript ハンドブック](https://www.typescriptlang.org/docs/)
- [SQLite3 ドライバ](https://github.com/mapbox/node-sqlite3)