"""
Wake-on-LAN (WoL) モジュール

MAC アドレスをターゲットに マジックパケットを生成・送信
"""

import socket
import logging
import re

logger = logging.getLogger(__name__)


class WakeOnLAN:
    """Wake-on-LAN マジックパケット管理クラス"""

    # マジックパケット定数
    MAGIC_PACKET_PREFIX = b"\xff" * 6  # FF FF FF FF FF FF
    MAC_ADDRESS_BYTES = 16  # 16回 MAC アドレスを繰り返す

    def __init__(
        self,
        mac_address: str,
        broadcast_ip: str = "255.255.255.255",
        broadcast_port: int = 9,
    ):
        """
        WoL インスタンスを初期化

        Args:
            mac_address: ターゲット PC の MAC アドレス（例: "AA:BB:CC:DD:EE:FF"）
            broadcast_ip: ブロードキャスト IP アドレス（デフォルト: 255.255.255.255）
            broadcast_port: ブロードキャストポート（デフォルト: 9）

        Raises:
            ValueError: 無効な MAC アドレス形式の場合
        """
        self.mac_address = self._validate_mac_address(mac_address)
        self.broadcast_ip = broadcast_ip
        self.broadcast_port = broadcast_port

        logger.info(
            f"WoL initialized - MAC: {self.mac_address}, "
            f"Broadcast: {broadcast_ip}: {broadcast_port}"
        )

    @staticmethod
    def _validate_mac_address(mac_address: str) -> str:
        """
        MAC アドレスのバリデーション

        Args:
            mac_address: MAC アドレス文字列

        Returns:
            正規化された MAC アドレス

        Raises:
            ValueError: 無効な MAC アドレス形式の場合
        """
        # 許可されたセパレータ: ":", "-", または なし
        mac_pattern = r"^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$|^([0-9A-Fa-f]{2}){6}$"

        if not re.match(mac_pattern, mac_address):
            raise ValueError(f"Invalid MAC address format: {mac_address}")

        # コロン区切りに正規化
        mac_clean = mac_address.replace("-", ":").upper()
        if len(mac_clean) == 12:  # セパレータなし
            mac_clean = ":".join([mac_clean[i : i + 2] for i in range(0, 12, 2)])

        return mac_clean

    def generate_magic_packet(self) -> bytes:
        """
        マジックパケットを生成

        Returns:
            マジックパケット（バイナリ）
        """
        # MAC アドレスをバイナリに変換
        mac_bytes = bytes.fromhex(self.mac_address.replace(":", ""))

        # マジックパケット = FF×6 + MAC×16
        magic_packet = self.MAGIC_PACKET_PREFIX + (mac_bytes * self.MAC_ADDRESS_BYTES)

        logger.debug(f"Generated magic packet: {magic_packet.hex()}")
        return magic_packet

    def send(self) -> bool:
        """
        マジックパケットを送信

        Returns:
            成功時 True、失敗時 False

        Raises:
            RuntimeError: ソケット操作失敗時
        """
        try:
            magic_packet = self.generate_magic_packet()

            # UDP ソケットを作成
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

            # ブロードキャストで送信
            sock.sendto(magic_packet, (self.broadcast_ip, self.broadcast_port))
            sock.close()

            logger.info(
                f"Magic packet sent to {self.mac_address} "
                f"via {self.broadcast_ip}:{self.broadcast_port}"
            )
            return True

        except socket.error as e:
            logger.error(f"Failed to send magic packet: {e}")
            raise RuntimeError(f"WoL send failed: {e}")

    def __repr__(self) -> str:
        """WoL インスタンスを文字列で表現"""
        return (
            f"WakeOnLAN(mac={self.mac_address}, "
            f"broadcast={self.broadcast_ip}:{self.broadcast_port})"
        )
