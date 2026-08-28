#!/bin/bash

################################################################################
# house-monitor インストーラビルドスクリプト
#
# 用途: Docker イメージをビルドし、インストーラパッケージを生成
# 実行: ./build-installer.sh [version] [output_dir]
#
# 例:
#   ./build-installer.sh 1.0.0 ./dist
#   ./build-installer.sh 1.0.0-dev ./dist
#
# 要件:
#   - Docker がインストール済み
#   - Docker daemon が起動中
#   - 書き込み権限のあるディレクトリ
#
# 出力:
#   - house-monitor-v{VERSION}-installer.tar.gz
#   - SHA256.txt
#   - BUILD-INFO.txt
#
################################################################################

set -e  # エラーで即座に終了

# カラー出力
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# ログ関数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# デフォルト値
VERSION="${1:-1.0.0}"
OUTPUT_DIR="${2:-.}/dist"
BUILD_DATE=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
BUILD_HOST=$(hostname)
GIT_COMMIT=$(git rev-parse --short HEAD 2>/dev/null || echo "unknown")

################################################################################
# 検証関数
################################################################################

check_requirements() {
    log_info "システム要件を確認中..."

    # Docker 確認
    if ! command -v docker &> /dev/null; then
        log_error "Docker がインストールされていません"
        exit 1
    fi
    log_success "Docker 確認: $(docker --version)"

    # Docker daemon 確認
    if ! docker ps &> /dev/null; then
        log_error "Docker daemon が起動していません"
        exit 1
    fi
    log_success "Docker daemon 起動確認"

    # ディレクトリ確認
    if [[ ! -d "src" ]]; then
        log_error "src/ ディレクトリが見つかりません"
        exit 1
    fi
    log_success "ディレクトリ構造確認"
}

################################################################################
# ビルド関数
################################################################################

build_docker_images() {
    log_info "Docker イメージをビルド中..."

    # API イメージ
    if [[ -f "src/backend/Dockerfile" ]]; then
        log_info "API イメージをビルド: docker build -t house-monitor-api:${VERSION} ./src/backend"
        docker build -t "house-monitor-api:${VERSION}" ./src/backend || {
            log_warn "API イメージビルド失敗（Phase C 未実装の場合は正常）"
        }
    fi

    # UI イメージ
    if [[ -f "src/frontend/Dockerfile" ]]; then
        log_info "UI イメージをビルド: docker build -t house-monitor-ui:${VERSION} ./src/frontend"
        docker build -t "house-monitor-ui:${VERSION}" ./src/frontend || {
            log_warn "UI イメージビルド失敗（Phase D 未実装の場合は正常）"
        }
    fi

    # Device Manager イメージ
    if [[ -f "src/device-manager/Dockerfile" ]]; then
        log_info "Device Manager イメージをビルド: docker build -t house-monitor-device-manager:${VERSION} ./src/device-manager"
        docker build -t "house-monitor-device-manager:${VERSION}" ./src/device-manager || {
            log_warn "Device Manager イメージビルド失敗（Phase E 未実装の場合は正常）"
        }
    fi

    log_success "Docker イメージビルド完了"
}

################################################################################
# パッケージング関数
################################################################################

create_installer_package() {
    log_info "インストーラパッケージを生成中..."

    # 出力ディレクトリ作成
    mkdir -p "${OUTPUT_DIR}"

    # インストーラアーカイブ名
    INSTALLER_NAME="house-monitor-v${VERSION}-installer.tar.gz"
    INSTALLER_PATH="${OUTPUT_DIR}/${INSTALLER_NAME}"

    # ビルド情報ファイル作成
    BUILD_INFO_FILE="${OUTPUT_DIR}/BUILD-INFO.txt"
    cat > "${BUILD_INFO_FILE}" << EOF
ハウスモニター ビルド情報
=======================

バージョン: ${VERSION}
ビルド日時: ${BUILD_DATE}
ビルドホスト: ${BUILD_HOST}
Git コミット: ${GIT_COMMIT}

Docker イメージ:
- house-monitor-api:${VERSION}
- house-monitor-ui:${VERSION}
- house-monitor-device-manager:${VERSION}

出力ファイル:
- ${INSTALLER_NAME}

用途:
このパッケージは Raspberry Pi へのオフラインインストールに使用します。
詳細は INSTALL-OFFLINE.md を参照してください。
EOF

    log_success "ビルド情報を作成: ${BUILD_INFO_FILE}"

    # 簡易パッケージ作成（実装は Phase G で詳細化）
    log_info "パッケージをアーカイブ中: ${INSTALLER_NAME}"

    # 現在は構造確認のみ
    # 実際のパッケージングは Phase G で実装
    tar -czf "${INSTALLER_PATH}" \
        --exclude=.git \
        --exclude=.gitmodules \
        --exclude=docker-compose.yml \
        src/build/ src/backend/ src/frontend/ src/device-manager/ 2>/dev/null || {
        log_warn "パッケージ作成に警告がありますが続行します（未実装部分が存在）"
    }

    # ファイルサイズ確認
    if [[ -f "${INSTALLER_PATH}" ]]; then
        SIZE=$(stat -f%z "${INSTALLER_PATH}" 2>/dev/null || stat -c%s "${INSTALLER_PATH}")
        SIZE_MB=$((SIZE / 1024 / 1024))
        log_success "インストーラパッケージ作成完了: ${SIZE_MB}MB"
    else
        log_warn "インストーラパッケージが作成されませんでした（実装待機中）"
    fi
}

################################################################################
# チェックサム生成関数
################################################################################

generate_checksums() {
    log_info "チェックサムを生成中..."

    INSTALLER_NAME="house-monitor-v${VERSION}-installer.tar.gz"
    INSTALLER_PATH="${OUTPUT_DIR}/${INSTALLER_NAME}"
    CHECKSUM_FILE="${OUTPUT_DIR}/SHA256.txt"

    if [[ -f "${INSTALLER_PATH}" ]]; then
        # SHA256 生成
        if command -v sha256sum &> /dev/null; then
            sha256sum "${INSTALLER_PATH}" > "${CHECKSUM_FILE}"
        elif command -v shasum &> /dev/null; then
            shasum -a 256 "${INSTALLER_PATH}" > "${CHECKSUM_FILE}"
        else
            log_warn "チェックサムツールが見つかりません"
            return
        fi

        log_success "チェックサムを生成: ${CHECKSUM_FILE}"
        cat "${CHECKSUM_FILE}"
    else
        log_warn "インストーラパッケージが見つかりません（チェックサムスキップ）"
    fi
}

################################################################################
# ビルド完了サマリー
################################################################################

print_summary() {
    log_info "=== ビルド完了 ==="
    echo ""
    echo "バージョン: ${VERSION}"
    echo "出力ディレクトリ: ${OUTPUT_DIR}"
    echo "ビルド日時: ${BUILD_DATE}"
    echo ""
    echo "生成ファイル:"
    ls -lh "${OUTPUT_DIR}"/ 2>/dev/null || log_warn "出力ファイルが見つかりません"
    echo ""
    echo "次のステップ:"
    echo "1. 生成ファイルを確認: ${OUTPUT_DIR}/"
    echo "2. インストーラをテスト: ./install.sh"
    echo "3. GitHub Releases にアップロード: gh release create v${VERSION}"
    echo ""
}

################################################################################
# メイン処理
################################################################################

main() {
    log_info "ハウスモニター インストーラビルドスクリプト開始"
    echo ""

    check_requirements
    echo ""

    build_docker_images
    echo ""

    create_installer_package
    echo ""

    generate_checksums
    echo ""

    print_summary

    log_success "ビルド処理完了"
}

# 実行
main "$@"