# House Monitor Device Manager

Raspberry Pi 用デバイス管理・制御システム

## 概要

このプロジェクトは、Raspberry Pi から以下のデバイスを制御します：

- **シーリングライト**: Arduino 経由 IR LED で赤外線リモコン制御
- **エアコン（Fujitsu）**: Arduino 経由 IR LED で赤外線リモコン制御
- **PC（Wake-on-LAN）**: GPIO リレー + Wake-on-LAN で電源制御

## システム要件

- Raspberry Pi 3 B+ 以上
- Python 3.11 以上
- Arduino Uno R3 × 2（IR LED 制御用）

## セットアップ

### 1. 仮想環境を作成

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# または
.\venv\Scripts\Activate.ps1  # Windows
```

### 2. 依存パッケージをインストール

```bash
pip install -r requirements-dev.txt
```

### 3. 環境変数を設定

```bash
cp .env.example .env
# .env ファイルを編集して、実際の値を設定
```

### 4. テストを実行

```bash
pytest
```

## 使用方法

### デバイスマネージャーを起動

```bash
python src/main.py
```

### REST API に接続

```bash
# デバイス一覧を取得
curl http://localhost:3000/api/devices

# デバイスに制御コマンドを送信
curl -X POST http://localhost:3000/api/devices/device-001/control \
  -H "Content-Type: application/json" \
  -d '{"command": "on"}'
```

## ディレクトリ構造
```text
device-manager/
├── src/
│ ├── main.py # エントリーポイント
│ ├── device_manager.py # 管理コア
│ ├── devices/ # デバイスドライバ
│ │ ├── arduino.py
│ │ ├── gpio.py
│ │ ├── ir_controller.py
│ │ └── pc_controller.py
│ ├── protocols/ # 通信プロトコル
│ │ ├── ir_protocol.py
│ │ ├── serial_protocol.py
│ │ └── wol_protocol.py
│ ├── config/ # 設定
│ │ ├── config.py
│ │ └── constants.py
│ ├── api/ # REST API クライアント
│ │ ├── client.py
│ │ └── models.py
│ ├── logging/ # ログ管理
│ │ └── logger.py
│ ├── utils/ # ユーティリティ
│ │ ├── crc.py
│ │ └── helpers.py
│ └── tests/ # テスト
│ ├── test_device_manager.py
│ ├── test_ir_controller.py
│ └── test_arduino.py
├── requirements.txt # 本番環境依存
├── requirements-dev.txt # 開発環境依存
├── setup.py # パッケージセットアップ
├── .pylintrc # Lint 設定
├── .flake8 # フォーマット設定
├── .env.example # 環境変数テンプレート
├── Dockerfile # Docker イメージ
└── README.md # このファイル
```


## Lint・テスト

### Lint チェック

```bash
pylint src/
flake8 src/
```

### 型チェック

```bash
mypy src/
```

### ユニットテスト

```bash
pytest
pytest --cov=src/  # カバレッジ付き
```

## 実装フェーズ

- [x] **E-01**: ディレクトリ構造初期化
- [ ] **E-02**: Python パッケージ管理・REST API クライアント
- [ ] **E-03**: GPIO リレー制御（PC Wake）
- [ ] **E-04**: Wake-on-LAN 実装
- [ ] **E-05**: Arduino シリアル通信実装
- [ ] **E-06**: IR LED 信号送信実装
- [ ] **E-07**: デバイスマネージャーコア実装
- [ ] **E-08**: テスト・動作確認

## ライセンス

MIT License

## 参考資料

- [Raspberry Pi GPIO チュートリアル](https://www.raspberrypi.com/documentation/computers/gpio.html)
- [PySerial ドキュメント](https://pyserial.readthedocs.io/)
- [Wake-on-LAN 仕様](https://en.wikipedia.org/wiki/Wake-on-LAN)