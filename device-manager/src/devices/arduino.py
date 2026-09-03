"""
Arduino シリアル通信ドライバ

Raspberry Pi と Arduino の シリアル通信を管理
PySerial を使用して IR LED 制御コマンドを送受信
"""

import logging
import time
from typing import Optional

import serial

logger = logging.getLogger(__name__)


class ArduinoController:
    """Arduino シリアル通信コントローラ"""

    # デバイス ID
    DEVICE_ID = "arduino_001"

    # デバイス種別
    DEVICE_TYPE = "Arduino"

    # コマンドタイプ
    CMD_IR_SEND = "IR_SEND"
    CMD_STATUS = "STATUS"
    CMD_RESET = "RESET"
    CMD_PING = "PING"

    # レスポンスコード
    RESP_OK = "OK"
    RESP_ERROR = "ERROR"

    def __init__(
        self,
        port: str,
        baudrate: int = 9600,
        timeout: float = 1.0,
        name: str = "Arduino",
    ):
        """
        Arduino コントローラを初期化

        Args:
            port: シリアルポート（例: /dev/ttyUSB0 または COM3）
            baudrate: ボーレート（デフォルト: 9600 bps）
            timeout: タイムアウト時間（秒）
            name: デバイス名

        Raises:
            ValueError: 無効なポートの場合
            RuntimeError: シリアルポート開放失敗時
        """
        if not isinstance(port, str) or not port:
            raise ValueError(f"Invalid serial port: {port}")
        if not isinstance(baudrate, int) or baudrate <= 0:
            raise ValueError(f"Invalid baudrate: {baudrate}")
        if not isinstance(timeout, (int, float)) or timeout <= 0:
            raise ValueError(f"Invalid timeout: {timeout}")

        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.name = name
        self.serial_conn: Optional[serial.Serial] = None
        self.is_connected = False

        logger.info(
            f"Arduino '{name}' initialized on port {port} "
            f"(baudrate: {baudrate}, timeout: {timeout}s)"
        )

    def connect(self) -> bool:
        """
        シリアルポートに接続

        Returns:
            接続成功時 True、失敗時 False

        Raises:
            RuntimeError: シリアルポート開放に失敗した場合
        """
        try:
            self.serial_conn = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=self.timeout,
            )
            self.is_connected = True
            logger.info(f"Arduino '{self.name}' connected on {self.port}")
            time.sleep(0.5)  # Arduino のリセット待機
            return True
        except serial.SerialException as e:
            logger.error(f"Failed to connect Arduino '{self.name}': {e}")
            self.is_connected = False
            raise RuntimeError(f"Arduino connection failed: {e}") from e

    def disconnect(self) -> bool:
        """
        シリアルポートから切断

        Returns:
            切断成功時 True
        """
        try:
            if self.serial_conn and self.is_connected:
                self.serial_conn.close()
                self.is_connected = False
                logger.info(f"Arduino '{self.name}' disconnected")
            return True
        except Exception as e:
            logger.error(f"Failed to disconnect Arduino '{self.name}': {e}")
            return False

    def send_command(self, command: str) -> bool:
        """
        コマンドを Arduino に送信

        Args:
            command: 送信するコマンド文字列

        Returns:
            送信成功時 True

        Raises:
            RuntimeError: ポートが開いていない場合
            ValueError: 無効なコマンドの場合
        """
        if not command or not isinstance(command, str):
            raise ValueError(f"Invalid command: {command}")

        if not self.is_connected or not self.serial_conn:
            raise RuntimeError("Arduino is not connected")

        try:
            # コマンドを送信（改行で終端）
            self.serial_conn.write((command + "\n").encode("utf-8"))
            logger.info(f"Command sent to Arduino '{self.name}': {command}")
            return True
        except serial.SerialException as e:
            logger.error(f"Failed to send command to Arduino '{self.name}': {e}")
            self.is_connected = False
            raise RuntimeError(f"Send command failed: {e}") from e

    def read_response(self, timeout: Optional[float] = None) -> str:
        """
        Arduino からのレスポンスを受信

        Args:
            timeout: タイムアウト時間（秒）。
                    指定なしの場合は初期化時の timeout を使用

        Returns:
            受信したレスポンス文字列

        Raises:
            RuntimeError: ポートが開いていない場合
            TimeoutError: タイムアウト時
        """
        if not self.is_connected or not self.serial_conn:
            raise RuntimeError("Arduino is not connected")

        if timeout is None:
            timeout = self.timeout

        # タイムアウトを一時的に変更
        original_timeout = self.serial_conn.timeout
        self.serial_conn.timeout = timeout

        try:
            response = self.serial_conn.readline().decode("utf-8").strip()

            if not response:
                raise TimeoutError(
                    f"No response from Arduino '{self.name}' (timeout: {timeout}s)"
                )

            logger.info(f"Response from Arduino '{self.name}': {response}")
            return response
        except serial.SerialException as e:
            logger.error(f"Failed to read response from Arduino '{self.name}': {e}")
            self.is_connected = False
            raise RuntimeError(f"Read response failed: {e}") from e
        finally:
            self.serial_conn.timeout = original_timeout

    def send_ir_signal(
        self, device_id: str, command: str, retry: int = 1
    ) -> dict:
        """
        IR LED 信号を送信

        Args:
            device_id: 制御対象デバイス ID（例: "light_001"）
            command: IR コマンド（例: "POWER_ON"）
            retry: リトライ回数

        Returns:
            実行結果辞書

        Raises:
            RuntimeError: 送信失敗時
            ValueError: 無効なパラメータ
        """
        if not device_id or not command:
            raise ValueError(f"Invalid parameters: device_id={device_id}, command={command}")

        for attempt in range(retry):
            try:
                # IR 信号送信コマンドを作成
                ir_cmd = "IR_SEND:" + device_id + ":" + command
                self.send_command(ir_cmd)

                # レスポンス受信
                response = self.read_response()

                if self.RESP_OK in response:
                    logger.info(
                        f"IR signal sent successfully to '{device_id}' "
                        f"(command: {command})"
                    )
                    return {
                        "success": True,
                        "device_id": self.DEVICE_ID,
                        "action": "send_ir_signal",
                        "target_device": device_id,
                        "command": command,
                        "status": "success",
                    }
                else:
                    logger.warning(f"IR send failed: {response}")
                    if attempt < retry - 1:
                        time.sleep(0.5)
                        continue
                    else:
                        raise RuntimeError(f"IR send failed after {retry} attempts")

            except Exception as e:
                logger.error(f"Failed to send IR signal: {e}")
                if attempt < retry - 1:
                    time.sleep(0.5)
                    continue
                else:
                    return {
                        "success": False,
                        "device_id": self.DEVICE_ID,
                        "action": "send_ir_signal",
                        "target_device": device_id,
                        "command": command,
                        "status": "error",
                        "error": str(e),
                    }

        raise RuntimeError("IR send failed after all retries")

    def ping(self, timeout: float = 1.0) -> bool:
        """
        Arduino に Ping を送信して接続確認

        Args:
            timeout: タイムアウト時間（秒）

        Returns:
            接続確認成功時 True

        Raises:
            RuntimeError: ポート接続なし
        """
        if not self.is_connected:
            raise RuntimeError("Arduino is not connected")

        try:
            self.send_command(self.CMD_PING)
            response = self.read_response(timeout)
            return self.RESP_OK in response
        except Exception as e:
            logger.error(f"Ping failed: {e}")
            return False

    def get_status(self) -> dict:
        """
        Arduino のステータスを取得

        Returns:
            ステータス情報辞書

        Raises:
            RuntimeError: 接続なし
        """
        return {
            "device_id": self.DEVICE_ID,
            "device_type": self.DEVICE_TYPE,
            "name": self.name,
            "port": self.port,
            "baudrate": self.baudrate,
            "is_connected": self.is_connected,
            "status": "connected" if self.is_connected else "disconnected",
        }

    def __repr__(self) -> str:
        """Arduino コントローラを文字列で表現"""
        status = "connected" if self.is_connected else "disconnected"
        return (
            f"ArduinoController(name='{self.name}', port='{self.port}', "
            f"baudrate={self.baudrate}, status={status})"
        )

    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.disconnect()
