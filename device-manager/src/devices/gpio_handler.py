"""
GPIO (Digital Output) Protocol Handler

Raspberry Pi の GPIO ピンを制御してリレーを駆動
"""

from typing import Dict, Any
import logging
import time
from .base_handler import ProtocolHandler, HandlerResponse, CommandResult

logger = logging.getLogger(__name__)


class GPIOHandler(ProtocolHandler):
    """
    GPIO プロトコルハンドラ
    
    Raspberry Pi GPIO ピンを通じてリレーを制御
    PC の起動・停止を実現
    """
    
    def __init__(self, gpio_controller):
        """
        初期化
        
        Args:
            gpio_controller: GPIOController インスタンス
        """
        self.gpio = gpio_controller
        self.protocol_name = "GPIO"
    
    def send_command(
        self,
        device_id: str,
        command_data: Dict[str, Any],
        timeout: float = 5.0
    ) -> HandlerResponse:
        """
        GPIO コマンドを実行
        
        Args:
            device_id: デバイス ID (例: "pc")
            command_data: {
                "pin": 17,
                "state": "HIGH" or "LOW",
                "duration": 1.0
            }
            timeout: タイムアウト秒数（GPIO では通常使用しない）
        
        Returns:
            実行結果
        """
        try:
            # コマンドデータから必要な値を抽出
            pin = command_data.get("pin")
            state_str = command_data.get("state", "HIGH")
            duration = command_data.get("duration", 0)
            
            if pin is None:
                return HandlerResponse(
                    success=False,
                    device_id=device_id,
                    protocol=self.protocol_name,
                    message="GPIO pin not specified",
                    result_code=CommandResult.INVALID_COMMAND,
                    error="Missing 'pin' in command_data"
                )
            
            # state_str を数値に変換
            state_value = 1 if state_str == "HIGH" else 0
            
            logger.info(
                f"Setting GPIO pin {pin} to {state_str} "
                f"(duration={duration}s)"
            )
            
            # GPIO を制御
            self.gpio.set_pin_state(pin, state_value, duration)
            
            # GPIO は即座に完了
            result = HandlerResponse(
                success=True,
                device_id=device_id,
                protocol=self.protocol_name,
                message=f"GPIO pin {pin} set to {state_str}",
                result_code=CommandResult.SUCCESS,
                details={
                    "pin": pin,
                    "state": state_str,
                    "duration": duration
                }
            )
            
            logger.info(
                f"GPIO command result: {device_id} -> "
                f"{result.result_code.value}"
            )
            
            return result
            
        except Exception as e:
            logger.error(f"GPIO handler error: {str(e)}", exc_info=True)
            return HandlerResponse(
                success=False,
                device_id=device_id,
                protocol=self.protocol_name,
                message=f"Error controlling GPIO: {str(e)}",
                result_code=CommandResult.FAILED,
                error=str(e)
            )
    
    def get_status(self, device_id: str) -> Dict[str, Any]:
        """
        デバイスのステータスを取得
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
        """
        return isinstance(command, str) and len(command) > 0
