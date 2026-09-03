"""
IR (赤外線) Protocol Handler

Arduino 経由で赤外線 LED から IR 信号を送信
"""

from typing import Dict, Any
import logging
import time
from .base_handler import ProtocolHandler, HandlerResponse, CommandResult

logger = logging.getLogger(__name__)


class IRHandler(ProtocolHandler):
    """
    IR プロトコルハンドラ
    
    エアコンなど赤外線リモコン対応デバイスの制御
    """
    
    def __init__(self, arduino_controller):
        """
        初期化
        
        Args:
            arduino_controller: ArduinoController インスタンス
        """
        self.arduino = arduino_controller
        self.protocol_name = "IR"
    
    def send_command(
        self,
        device_id: str,
        command_data: Dict[str, Any],
        timeout: float = 5.0
    ) -> HandlerResponse:
        """
        IR コマンドを送信
        
        Args:
            device_id: デバイス ID (例: "ac")
            command_data: {
                "code": "0xXXXXXXXX",
                "bits": 32,
                "format": "NEC"
            }
            timeout: タイムアウト秒数
        
        Returns:
            実行結果
        """
        try:
            # コマンドデータから必要な値を抽出
            ir_code = command_data.get("code")
            bits = command_data.get("bits", 32)
            
            if not ir_code:
                return HandlerResponse(
                    success=False,
                    device_id=device_id,
                    protocol=self.protocol_name,
                    message="IR code not provided",
                    result_code=CommandResult.INVALID_COMMAND,
                    error="Missing 'code' in command_data"
                )
            
            logger.info(
                f"Sending IR command to {device_id}: "
                f"code={ir_code}, bits={bits}"
            )
            
            # Arduino へコマンド送信
            # フォーマット: "IR_SEND:<code>:<bits>"
            command_str = "IR_SEND:" + ir_code + ":" + str(bits)
            self.arduino.send_command(command_str)
            
            # 応答を読み込み（timeout 秒待機）
            response_text = self.arduino.read_response(timeout=timeout)
            
            # 応答を解析
            success = "OK" in response_text or "SUCCESS" in response_text
            
            result = HandlerResponse(
                success=success,
                device_id=device_id,
                protocol=self.protocol_name,
                message=f"IR signal sent: {ir_code}",
                result_code=CommandResult.SUCCESS if success else CommandResult.FAILED,
                details={
                    "code": ir_code,
                    "bits": bits,
                    "arduino_response": response_text
                }
            )
            
            logger.info(
                f"IR command result: {device_id} -> "
                f"{result.result_code.value}"
            )
            
            return result
            
        except TimeoutError:
            return HandlerResponse(
                success=False,
                device_id=device_id,
                protocol=self.protocol_name,
                message=f"Timeout waiting for Arduino response (>{timeout}s)",
                result_code=CommandResult.TIMEOUT,
                error=f"Arduino response timeout after {timeout}s"
            )
        
        except Exception as e:
            logger.error(f"IR handler error: {str(e)}", exc_info=True)
            return HandlerResponse(
                success=False,
                device_id=device_id,
                protocol=self.protocol_name,
                message=f"Error sending IR command: {str(e)}",
                result_code=CommandResult.FAILED,
                error=str(e)
            )
    
    def get_status(self, device_id: str) -> Dict[str, Any]:
        """
        デバイスのステータスを取得
        
        IR デバイスはステートレス（常に OK）
        """
        return {
            "device_id": device_id,
            "protocol": self.protocol_name,
            "status": "OK",
            "type": "stateless"
        }
    
    def validate_command(
        self,
        device_id: str,
        command: str
    ) -> bool:
        """
        コマンドが有効か検証
        
        実装は DeviceController で行う
        """
        return isinstance(command, str) and len(command) > 0
