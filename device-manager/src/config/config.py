"""
Device Manager 設定モジュール

環境変数から設定を読み込み、グローバル設定を管理
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# .env ファイルを読み込み
load_dotenv(Path(__file__).parent.parent.parent / ".env")


class Config:
    """基本設定クラス"""

    # ログ設定
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

    # REST API サーバー設定
    API_SERVER_HOST = os.getenv("API_SERVER_HOST", "localhost")
    API_SERVER_PORT = int(os.getenv("API_SERVER_PORT", 3000))
    API_BASE_URL = os.getenv("API_BASE_URL", f"http://{API_SERVER_HOST}:{API_SERVER_PORT}/api")

    # Raspberry Pi GPIO 設定
    GPIO_MODE = os.getenv("GPIO_MODE", "BCM")
    RELAY_PIN = int(os.getenv("RELAY_PIN", 17))

    # Arduino シリアル通信設定
    SERIAL_PORT = os.getenv("SERIAL_PORT", "/dev/ttyUSB0")
    SERIAL_BAUDRATE = int(os.getenv("SERIAL_BAUDRATE", 9600))
    SERIAL_TIMEOUT = float(os.getenv("SERIAL_TIMEOUT", 1.0))

    # IR LED 設定
    IR_CARRIER_FREQUENCY = int(os.getenv("IR_CARRIER_FREQUENCY", 38))
    IR_LED_PIN = int(os.getenv("IR_LED_PIN", 9))

    # Wake-on-LAN 設定
    WOL_BROADCAST_IP = os.getenv("WOL_BROADCAST_IP", "255.255.255.255")
    WOL_BROADCAST_PORT = int(os.getenv("WOL_BROADCAST_PORT", 9))
    PC_MAC_ADDRESS = os.getenv("PC_MAC_ADDRESS", "00:00:00:00:00:00")

    def __repr__(self) -> str:
        """設定を文字列で表現"""
        return (
            f"Config(LOG_LEVEL={self.LOG_LEVEL}, "
            f"API={self.API_BASE_URL}, "
            f"RELAY_PIN={self.RELAY_PIN}, "
            f"SERIAL_PORT={self.SERIAL_PORT})"
        )


# グローバル設定インスタンス
config = Config()
