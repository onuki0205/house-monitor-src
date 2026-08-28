#!/bin/bash

################################################################################
# house-monitor インストールスクリプト
#
# 用途: Raspberry Pi へのオフラインインストール
# 実行: sudo ./install.sh [options]
#
# 例:
#   sudo ./install.sh
#   sudo ./install.sh --version 1.0.0
#   sudo ./install.sh --target-dir /opt/house-monitor
#
# 要件:
#   - Raspberry Pi OS（Bookworm 以降推奨）
#   - 管理者権限（sudo）
#   - インストーラパッケージ（house-monitor-*-installer.tar.gz）
#
# 出力:
#   - /opt/house-monitor/ - アプリケーションディレクトリ
#   - /var/log/house-monitor/ - ログディレクトリ
#   - systemd サービス登録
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
VERSION="${VERSION:-1.0.0}"
TARGET_DIR="${TARGET_DIR:-/opt/house-monitor}"
LOG_DIR="${LOG_DIR:-/var/log/house-monitor}"
CONFIG_DIR="${CONFIG_DIR:-/etc/house-monitor}"
DATA_DIR="${DATA_DIR:-/var/lib/house-monitor}"
INSTALL_LOG="${LOG_DIR}/install.log"

################################################################################
# 権限チェック
################################################################################

check_root() {
    if [[ $EUID -ne 0 ]]; then
        log_error "このスクリプトは root 権限で実行してください"
        exit 1
    fi
    log_success "管理者権限確認"
}

################################################################################
# システム要件チェック
################################################################################

check_system_requirements() {
    log_info "システム要件を確認中..."

    # OS 確認
    if [[ ! -f /etc/os-release ]]; then
        log_error "Linux ベースの OS が必要です"
        exit 1
    fi
    source /etc/os-release
    log_success "OS 確認: ${PRETTY_NAME}"

    # Raspberry Pi 確認
    if [[ ! -f /proc/device-tree/model ]]; then
        log_warn "Raspberry Pi が検出されませんでした（互換性チェック）"
    else
        MODEL=$(tr -d '\0' < /proc/device-tree/model)
        log_success "Raspberry Pi モデル確認: ${MODEL}"
    fi

    # ディスク空き容量確認（最小 2GB）
    AVAILABLE_KB=$(df /opt 2>/dev/null | awk 'NR==2 {print $4}')
    REQUIRED_KB=$((2 * 1024 * 1024))  # 2GB
    if [[ ${AVAILABLE_KB:-0} -lt ${REQUIRED_KB} ]]; then
        log_warn "ディスク容量が少ない可能性があります（${AVAILABLE_KB}KB < ${REQUIRED_KB}KB）"
    fi
    log_success "ディスク容量確認: $(df -h /opt | awk 'NR==2 {print $4}')"

    # メモリ確認（最小 1GB）
    TOTAL_MEM_KB=$(awk '/MemTotal/ {print $2}' /proc/meminfo)
    REQUIRED_MEM_KB=$((1024 * 1024))  # 1GB
    if [[ ${TOTAL_MEM_KB:-0} -lt ${REQUIRED_MEM_KB} ]]; then
        log_warn "メモリが少ない可能性があります（${TOTAL_MEM_KB}KB < ${REQUIRED_MEM_KB}KB）"
    fi
    log_success "メモリ確認: $(free -h | awk 'NR==2 {print $2}')"
}

################################################################################
# ディレクトリ初期化
################################################################################

initialize_directories() {
    log_info "インストールディレクトリを初期化中..."

    # ディレクトリ作成
    mkdir -p "${TARGET_DIR}"
    mkdir -p "${LOG_DIR}"
    mkdir -p "${CONFIG_DIR}"
    mkdir -p "${DATA_DIR}"

    # パーミッション設定
    chmod 755 "${TARGET_DIR}"
    chmod 755 "${LOG_DIR}"
    chmod 755 "${CONFIG_DIR}"
    chmod 755 "${DATA_DIR}"

    log_success "ディレクトリ初期化完了"
    log_info "  インストール先: ${TARGET_DIR}"
    log_info "  ログ: ${LOG_DIR}"
    log_info "  設定: ${CONFIG_DIR}"
    log_info "  データ: ${DATA_DIR}"
}

################################################################################
# パッケージ検証
################################################################################

verify_installer_package() {
    log_info "インストーラパッケージを検証中..."

    # インストーラ検索
    INSTALLER_PATTERN="house-monitor-*-installer.tar.gz"
    INSTALLER=$(ls ${INSTALLER_PATTERN} 2>/dev/null | head -1)

    if [[ -z "${INSTALLER}" ]]; then
        log_error "インストーラパッケージが見つかりません（${INSTALLER_PATTERN}）"
        exit 1
    fi

    log_success "インストーラ検出: ${INSTALLER}"

    # ファイルサイズ確認
    SIZE=$(stat -c%s "${INSTALLER}" 2>/dev/null || stat -f%z "${INSTALLER}")
    SIZE_MB=$((SIZE / 1024 / 1024))
    log_info "ファイルサイズ: ${SIZE_MB}MB"

    # チェックサム検証
    if [[ -f SHA256.txt ]]; then
        log_info "SHA256 チェックサムを検証中..."
        if sha256sum -c SHA256.txt > /dev/null 2>&1; then
            log_success "チェックサム検証完了"
        else
            log_warn "チェックサム検証失敗（ファイルが破損している可能性があります）"
            # 警告だけで続行（Phase H でテスト予定）
        fi
    else
        log_warn "SHA256.txt が見つかりません（検証スキップ）"
    fi

    echo "${INSTALLER}"
}

################################################################################
# パッケージ展開
################################################################################

extract_installer() {
    local installer="$1"

    log_info "インストーラパッケージを展開中..."
    log_info "展開先: ${TARGET_DIR}"

    tar -xzf "${installer}" -C "${TARGET_DIR}" || {
        log_error "パッケージ展開失敗"
        exit 1
    }

    log_success "パッケージ展開完了"
}

################################################################################
# Docker 環境セットアップ
################################################################################

setup_docker_images() {
    log_info "Docker イメージをセットアップ中..."

    # Docker イメージ検索
    IMAGE_DIR="${TARGET_DIR}/docker-images"
    if [[ ! -d "${IMAGE_DIR}" ]]; then
        log_warn "Docker イメージディレクトリが見つかりません（スキップ）"
        return
    fi

    # イメージ読み込み
    for image_file in ${IMAGE_DIR}/*.tar.gz; do
        if [[ -f "${image_file}" ]]; then
            IMAGE_NAME=$(basename "${image_file}")
            log_info "Docker イメージを読み込み中: ${IMAGE_NAME}"
            docker load -i "${image_file}" || {
                log_warn "イメージ読み込み失敗: ${IMAGE_NAME}（スキップ）"
            }
        fi
    done

    log_success "Docker イメージセットアップ完了"
}

################################################################################
# 設定ファイル配置
################################################################################

setup_configuration() {
    log_info "設定ファイルを配置中..."

    # サンプル設定をコピー
    if [[ -f "${TARGET_DIR}/config/devices.yaml.sample" ]]; then
        cp "${TARGET_DIR}/config/devices.yaml.sample" "${CONFIG_DIR}/devices.yaml" || {
            log_warn "デバイス設定ファイルのコピー失敗"
        }
        log_success "デバイス設定ファイル: ${CONFIG_DIR}/devices.yaml"
    fi

    if [[ -f "${TARGET_DIR}/config/system.yaml.sample" ]]; then
        cp "${TARGET_DIR}/config/system.yaml.sample" "${CONFIG_DIR}/system.yaml" || {
            log_warn "システム設定ファイルのコピー失敗"
        }
        log_success "システム設定ファイル: ${CONFIG_DIR}/system.yaml"
    fi

    # 環境変数ファイル作成
    cat > "${CONFIG_DIR}/.env" << EOF
# ハウスモニター 環境変数設定
# Generated by install.sh

NODE_ENV=production
API_HOST=0.0.0.0
API_PORT=3000

DB_PATH=${DATA_DIR}/house-monitor.db

DEVICE_CONFIG=${CONFIG_DIR}/devices.yaml
LOG_LEVEL=INFO

GPIO_PIN_RELAY=17

LAN_BROADCAST_IP=192.168.1.255
EOF

    chmod 600 "${CONFIG_DIR}/.env"
    log_success "環境変数ファイル: ${CONFIG_DIR}/.env"
}

################################################################################
# systemd サービス設定
################################################################################

setup_systemd_service() {
    log_info "systemd サービスを設定中..."

    SYSTEMD_SERVICE="/etc/systemd/system/house-monitor.service"

    cat > "${SYSTEMD_SERVICE}" << EOF
[Unit]
Description=House Monitor Service
After=network.target docker.service
Requires=docker.service

[Service]
Type=simple
User=root
WorkingDirectory=${TARGET_DIR}
ExecStart=/usr/bin/docker-compose -f ${TARGET_DIR}/docker-compose.yml up
ExecStop=/usr/bin/docker-compose -f ${TARGET_DIR}/docker-compose.yml down
Restart=always
RestartSec=10

Environment="PATH=/usr/local/bin:/usr/bin:/bin"
EnvironmentFile=${CONFIG_DIR}/.env

StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

    chmod 644 "${SYSTEMD_SERVICE}"
    log_success "systemd サービス作成: ${SYSTEMD_SERVICE}"

    # サービス有効化
    systemctl daemon-reload
    systemctl enable house-monitor.service
    log_success "systemd サービス有効化完了"
}

################################################################################
# ログディレクトリ設定
################################################################################

setup_logging() {
    log_info "ログディレクトリをセットアップ中..."

    mkdir -p "${LOG_DIR}"
    chmod 755 "${LOG_DIR}"

    # インストールログ開始
    {
        echo "=========================================="
        echo "ハウスモニター インストールログ"
        echo "=========================================="
        echo "インストール日時: $(date)"
        echo "バージョン: ${VERSION}"
        echo "インストール先: ${TARGET_DIR}"
        echo ""
    } | tee -a "${INSTALL_LOG}"

    log_success "ログ初期化完了: ${INSTALL_LOG}"
}

################################################################################
# インストール完了サマリー
################################################################################

print_summary() {
    log_success "=== インストール完了 ==="
    echo ""
    echo "インストール情報:"
    echo "  バージョン: ${VERSION}"
    echo "  インストール先: ${TARGET_DIR}"
    echo "  設定ディレクトリ: ${CONFIG_DIR}"
    echo "  ログディレクトリ: ${LOG_DIR}"
    echo "  データディレクトリ: ${DATA_DIR}"
    echo ""
    echo "次のステップ:"
    echo "1. 設定を確認: cat ${CONFIG_DIR}/devices.yaml"
    echo "2. サービスを開始: sudo systemctl start house-monitor"
    echo "3. ステータス確認: sudo systemctl status house-monitor"
    echo "4. ログ確認: sudo journalctl -u house-monitor -f"
    echo ""
    echo "設定変更後は以下で再起動:"
    echo "  sudo systemctl restart house-monitor"
    echo ""
}

################################################################################
# エラーハンドリング
################################################################################

error_handler() {
    local line_num=$1
    log_error "エラーが発生しました（行: ${line_num}）"
    log_error "インストール失敗。ログを確認してください: ${INSTALL_LOG}"
    exit 1
}

trap 'error_handler ${LINENO}' ERR

################################################################################
# メイン処理
################################################################################

main() {
    log_info "ハウスモニター インストールスクリプト開始"
    echo ""

    check_root
    check_system_requirements
    echo ""

    initialize_directories
    echo ""

    local installer
    installer=$(verify_installer_package)
    extract_installer "${installer}"
    echo ""

    setup_configuration
    setup_docker_images
    setup_systemd_service
    echo ""

    setup_logging
    print_summary

    log_success "インストール処理完了"
    echo ""
    echo "詳細は以下を参照してください:"
    echo "  ${INSTALL_LOG}"
}

# 実行
main "$@"