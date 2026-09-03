"""
PC 制御デバイス

GPIO リレーと Wake-on-LAN (WoL) を組み合わせて PC を制御
"""

import logging
from typing import Dict, Any
from src.devices.relay import Relay
from src.devices.gpio import get_gpio
from src.config import config

logger = logging.getLogger(__name__)


class PCController:
    """PC 制御クラス"""

    DEVICE_ID = "pc-001"
    DEVICE_NAME = "PC（WoL + GPIO リレー）"

    def __init__(self):
        """PC コントローラを初期化"""
        # GPIO リレーを初期化
        self.relay = Relay(get_gpio(), config.RELAY_PIN, name="PC Power Relay")
        self.is_powered_on = False

        logger.info(f"PC Controller initialized - Device: {self.DEVICE_NAME}")

    def power_on(self) -> Dict[str, Any]:
        """
        PC の電源を ON にする

        Returns:
            実行結果
        """
        try:
            logger.info("Powering ON PC via GPIO relay...")

            # リレーをパルス出力（0.5秒 ON）- PC 電源ボタンをシミュレート
            self.relay.pulse(duration=0.5)

            self.is_powered_on = True

            return {
                "success": True,
                "device_id": self.DEVICE_ID,
                "action": "power_on",
                "status": "success",
                "message": "PC power ON command sent via relay",
            }

        except Exception as e:
            logger.error(f"Failed to power on PC: {e}")
            return {
                "success": False,
                "device_id": self.DEVICE_ID,
                "action": "power_on",
                "status": "error",
                "error": str(e),
            }

    def power_off(self) -> Dict[str, Any]:
        """
        PC の電源を OFF にする（ソフトシャットダウン指示）

        Returns:
            実行結果
        """
        try:
            logger.info("Sending power OFF signal to PC...")

            # リレーを長押し（5秒）- PC シャットダウンボタンをシミュレート
            self.relay.pulse(duration=5.0)

            self.is_powered_on = False

            return {
                "success": True,
                "device_id": self.DEVICE_ID,
                "action": "power_off",
                "status": "success",
                "message": "PC power OFF command sent via relay",
            }

        except Exception as e:
            logger.error(f"Failed to power off PC: {e}")
            return {
                "success": False,
                "device_id": self.DEVICE_ID,
                "action": "power_off",
                "status": "error",
                "error": str(e),
            }

    def force_shutdown(self) -> Dict[str, Any]:
        """
        PC の強制シャットダウン（電源ボタン長押し）

        Returns:
            実行結果
        """
        try:
            logger.warning("Forcing PC shutdown via power button...")

            # リレーを長押し（10秒）- 強制シャットダウン
            self.relay.pulse(duration=10.0)

            self.is_powered_on = False

            return {
                "success": True,
                "device_id": self.DEVICE_ID,
                "action": "force_shutdown",
                "status": "success",
                "message": "PC force shutdown command sent",
            }

        except Exception as e:
            logger.error(f"Failed to force shutdown PC: {e}")
            return {
                "success": False,
                "device_id": self.DEVICE_ID,
                "action": "force_shutdown",
                "status": "error",
                "error": str(e),
            }

    def get_status(self) -> Dict[str, Any]:
        """
        PC の状態を取得

        Returns:
            PC の状態情報
        """
        return {
            "device_id": self.DEVICE_ID,
            "device_name": self.DEVICE_NAME,
            "relay_state": "ON" if self.relay.is_on else "OFF",
            "is_powered_on": self.is_powered_on,
            "relay_pin": config.RELAY_PIN,
        }

    def send_command(self, command: str, value: str = None) -> Dict[str, Any]:
        """
        PC に制御コマンドを送信

        Args:
            command: コマンド（"on", "off", "force_shutdown"）
            value: コマンド値（オプション）

        Returns:
            実行結果
        """
        command_lower = command.lower()

        if command_lower == "on":
            return self.power_on()
        elif command_lower == "off":
            return self.power_off()
        elif command_lower == "force_shutdown":
            return self.force_shutdown()
        elif command_lower == "status":
            return self.get_status()
        else:
            error_msg = f"Unknown command: {command}"
            logger.error(error_msg)
            return {
                "success": False,
                "device_id": self.DEVICE_ID,
                "action": command,
                "status": "error",
                "error": error_msg,
            }

    def __repr__(self) -> str:
        """PC コントローラを文字列で表現"""
        return f"PCController(device_id='{self.DEVICE_ID}', relay={self.relay})"