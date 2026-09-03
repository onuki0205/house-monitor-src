"""
PC デバイス統合制御

WoL + GPIO リレーの統合制御で、複数の方法で PC を制御
"""

import logging
from typing import Dict, Any
from src.devices.pc_controller import PCController
from src.devices.wol_controller import WoLController

logger = logging.getLogger(__name__)


class PCDevice:
    """PC 統合制御クラス"""

    DEVICE_ID = "pc-device-001"
    DEVICE_NAME = "PC（統合制御）"

    # 制御方法の優先順位
    CONTROL_METHOD_WOL = "wol"
    CONTROL_METHOD_RELAY = "relay"
    CONTROL_METHOD_HYBRID = "hybrid"  # WoL 優先、失敗時にリレー

    def __init__(self, method: str = CONTROL_METHOD_HYBRID):
        """
        PC デバイスを初期化

        Args:
            method: 制御方法（"wol", "relay", "hybrid"）

        Raises:
            ValueError: 無効な制御方法の場合
        """
        if method not in (
            self.CONTROL_METHOD_WOL,
            self.CONTROL_METHOD_RELAY,
            self.CONTROL_METHOD_HYBRID,
        ):
            raise ValueError(f"Invalid control method: {method}")

        self.method = method

        # コントローラを初期化
        self.pc_controller = None
        self.wol_controller = None

        if method in (self.CONTROL_METHOD_RELAY, self.CONTROL_METHOD_HYBRID):
            self.pc_controller = PCController()

        if method in (self.CONTROL_METHOD_WOL, self.CONTROL_METHOD_HYBRID):
            try:
                self.wol_controller = WoLController()
            except ValueError as e:
                if method == self.CONTROL_METHOD_WOL:
                    raise
                logger.warning(f"WoL not available: {e}. Falling back to relay only.")
                self.wol_controller = None

        logger.info(f"PC Device initialized with method: {method}")

    def power_on(self) -> Dict[str, Any]:
        """
        PC の電源を ON にする

        Returns:
            実行結果
        """
        if self.method == self.CONTROL_METHOD_RELAY:
            return self.pc_controller.power_on()

        elif self.method == self.CONTROL_METHOD_WOL:
            return self.wol_controller.power_on_via_wol()

        elif self.method == self.CONTROL_METHOD_HYBRID:
            # ハイブリッド: WoL 優先、失敗時にリレー
            if self.wol_controller:
                result = self.wol_controller.power_on_via_wol()
                if result["success"]:
                    return result

                logger.warning("WoL failed, falling back to relay...")

            return self.pc_controller.power_on()

    def power_off(self) -> Dict[str, Any]:
        """
        PC の電源を OFF にする

        Returns:
            実行結果
        """
        if self.method == self.CONTROL_METHOD_RELAY:
            return self.pc_controller.power_off()

        elif self.method == self.CONTROL_METHOD_WOL:
            return {
                "success": False,
                "device_id": self.DEVICE_ID,
                "action": "power_off",
                "status": "error",
                "error": "Power off not supported via WoL",
            }

        elif self.method == self.CONTROL_METHOD_HYBRID:
            # リレーを使用
            return self.pc_controller.power_off()

    def force_shutdown(self) -> Dict[str, Any]:
        """
        PC の強制シャットダウン

        Returns:
            実行結果
        """
        if (
            self.method == self.CONTROL_METHOD_RELAY
            or self.method == self.CONTROL_METHOD_HYBRID
        ):
            return self.pc_controller.force_shutdown()

        return {
            "success": False,
            "device_id": self.DEVICE_ID,
            "action": "force_shutdown",
            "status": "error",
            "error": "Force shutdown not supported via WoL",
        }

    def get_status(self) -> Dict[str, Any]:
        """
        PC の状態を取得

        Returns:
            PC の状態情報
        """
        status = {
            "device_id": self.DEVICE_ID,
            "device_name": self.DEVICE_NAME,
            "control_method": self.method,
        }

        if self.pc_controller:
            status["relay"] = self.pc_controller.get_status()

        if self.wol_controller:
            status["wol"] = self.wol_controller.get_status()

        return status

    def send_command(self, command: str) -> Dict[str, Any]:
        """
        PC に制御コマンドを送信

        Args:
            command: コマンド（"on", "off", "force_shutdown", "status"）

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
        """PC デバイスを文字列で表現"""
        return f"PCDevice(method={self.method})"
