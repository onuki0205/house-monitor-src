"""
Socket Client - UnifiedDeviceController との IPC
"""

import socket
import json
import logging
import time
from typing import Dict, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class SocketClient:
    """
    UnifiedDeviceController との通信クライアント
    """
    
    def __init__(
        self,
        socket_path: str = "/tmp/device_controller.sock",
        timeout: float = 10.0
    ):
        """
        初期化
        """
        self.socket_path = socket_path
        self.timeout = timeout
    
    def send_request(
        self,
        device_id: str,
        command: str,
        priority: str = "NORMAL",
        timeout: float = 5.0
    ) -> Dict[str, Any]:
        """
        デバイスコマンドリクエストを送信
        """
        request = {
            "action": "execute",
            "device_id": device_id,
            "command": command,
            "priority": priority,
            "timeout": timeout
        }
        
        return self._send_json_request(request)
    
    def list_devices(self) -> Dict[str, Any]:
        """
        デバイス一覧を取得
        """
        request = {"action": "list_devices"}
        return self._send_json_request(request)
    
    def list_commands(self, device_id: str) -> Dict[str, Any]:
        """
        デバイスのコマンド一覧を取得
        """
        request = {
            "action": "list_commands",
            "device_id": device_id
        }
        return self._send_json_request(request)
    
    def get_status(self, device_id: str) -> Dict[str, Any]:
        """
        デバイスのステータスを取得
        """
        request = {
            "action": "get_status",
            "device_id": device_id
        }
        return self._send_json_request(request)
    
    def _send_json_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        JSON リクエストを送信して応答を受信
        """
        try:
            # ソケットを作成
            sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            
            # コントローラに接続
            logger.debug(f"Connecting to {self.socket_path}")
            sock.connect(self.socket_path)
            
            # リクエストを JSON で送信
            request_json = json.dumps(request, ensure_ascii=False)
            logger.debug(f"Sending: {request_json}")
            sock.sendall(request_json.encode('utf-8') + b'\n')
            
            # レスポンスを受信
            response_data = sock.recv(8192).decode('utf-8')
            logger.debug(f"Received: {response_data}")
            
            sock.close()
            
            # JSON をパース
            response = json.loads(response_data)
            return response
        
        except ConnectionRefusedError:
            logger.error("Connection refused. Controller not running?")
            return {
                "success": False,
                "error": "Controller not running. Start with: python -m src.devices.device_controller"
            }
        
        except socket.timeout:
            logger.error(f"Socket timeout (>{self.timeout}s)")
            return {
                "success": False,
                "error": f"Request timeout (>{self.timeout}s)"
            }
        
        except FileNotFoundError:
            logger.error(f"Socket file not found: {self.socket_path}")
            return {
                "success": False,
                "error": f"Socket not found: {self.socket_path}\n"
                         f"Make sure the controller is running."
            }
        
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON response: {e}")
            return {
                "success": False,
                "error": f"Invalid response from controller: {e}"
            }
        
        except Exception as e:
            logger.error(f"Unexpected error: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }
