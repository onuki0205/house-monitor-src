# マルチステージビルド
# Stage 1: ビルド
FROM python:3.11-slim as builder

WORKDIR /build

# 依存パッケージをインストール（テスト用）
COPY requirements-dev.txt requirements.txt ./
RUN pip install --user --no-cache-dir -r requirements-dev.txt

# Stage 2: 実行環境
FROM python:3.11-slim

WORKDIR /app

# ビルドステージから依存をコピー
COPY --from=builder /root/.local /root/.local

# PATH 設定
ENV PATH=/root/.local/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# ソースコードをコピー
COPY src/ /app/src/
COPY data/ /app/data/
COPY setup.py README.md /app/

# Windows Docker 用：ユニットテスト実行
# ラズパイ Docker 用：イメージビルドのみ（service 実行は後で）
CMD ["python", "-m", "pytest", "src/tests/", "-v", "--tb=short"]
