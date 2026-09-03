"""
WoL デバイスコントローラ

Wake-on-LAN を使用して PC をリモート起動
"""

import logging
from typing import Dict, Any
from src.devices.wol import WakeOnLAN
from src.config import config

logger = logging.getLogger(__name__)


class WoLController:
    """WoL コントローラクラス"""

    DEVICE_ID = "pc-wol-001"
    DEVICE_NAME = "PC（WoL）"

    def __init__(
        self, mac_address: str = None, broadcast_ip: str = None, broadcast_port: int = 9
    ):
        """
        WoL コントローラを初期化

        Args:
            mac_address: PC の MAC アドレス（config から取得しない場合）
            broadcast_ip: ブロードキャスト IP（デフォルト: config.WOL_BROADCAST_IP）
            broadcast_port: ブロードキャストポート（デフォルト: 9）

        Raises:
            ValueError: MAC アドレスが指定されていない場合
        """
        # MAC アドレスを取得
        self.mac_address = mac_address or config.PC_MAC_ADDRESS

        if not self.mac_address or self.mac_address == "00:00:00:00:00:00":
            raise ValueError("PC_MAC_ADDRESS is not configured. Set it in .env file.")

        # ブロードキャスト設定
        self.broadcast_ip = broadcast_ip or config.WOL_BROADCAST_IP
        self.broadcast_port = broadcast_port or config.WOL_BROADCAST_PORT

        # WoL インスタンスを作成
        self.wol = WakeOnLAN(
            mac_address=self.mac_address,
            broadcast_ip=self.broadcast_ip,
            broadcast_port=self.broadcast_port,
        )

        self.last_wol_sent = None

        logger.info(
            f"WoL Controller initialized - MAC: {self.mac_address}, "
            f"Broadcast: {self.broadcast_ip}: {self.broadcast_port}"
        )

    def power_on_via_wol(self, retry: int = 1) -> Dict[str, Any]:
        """
        WoL でPC の電源を ON にする

        Args:
            retry: 送信リトライ回数（デフォルト: 1）

        Returns:
            実行結果
        """
        try:
            logger.info(
                f"Sending WoL magic packet to {self.mac_address} (retry={retry})"
            )

            # マジックパケットを送信
            for attempt in range(retry):
                try:
                    self.wol.send()
                    self.last_wol_sent = True
                    break
                except RuntimeError:
                    if attempt == retry - 1:
                        raise
                    logger.warning(f"Attempt {attempt + 1} failed, retrying...")

            return {
                "success": True,
                "device_id": self.DEVICE_ID,
                "action": "wol_power_on",
                "status": "success",
                "message": f"WoL magic packet sent to {self.mac_address}",
                "mac_address": self.mac_address,
            }

        except Exception as e:
            logger.error(f"Failed to send WoL: {e}")
            return {
                "success": False,
                "device_id": self.DEVICE_ID,
                "action": "wol_power_on",
                "status": "error",
                "error": str(e),
                "mac_address": self.mac_address,
            }

    def get_status(self) -> Dict[str, Any]:
        """
        WoL デバイスの状態を取得

        Returns:
            デバイス状態情報
        """
        return {
            "device_id": self.DEVICE_ID,
            "device_name": self.DEVICE_NAME,
            "mac_address": self.mac_address,
            "broadcast_ip": self.broadcast_ip,
            "broadcast_port": self.broadcast_port,
            "last_wol_sent": self.last_wol_sent,
        }

    def __repr__(self) -> str:
        """WoL コントローラを文字列で表現"""
        return f"WoLController(mac={self.mac_address})"
