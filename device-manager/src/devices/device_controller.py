"""
Unified Device Controller

複数プロトコルに対応した統一デバイスコントローラ
"""

import logging
import json
from typing import Dict, List, Any, Optional
from datetime import datetime

from .device_registry import DeviceRegistry
from .base_handler import ProtocolHandler, HandlerResponse
from .ir_handler import IRHandler
from .rf_handler import RFHandler
from .gpio_handler import GPIOHandler

logger = logging.getLogger(__name__)


class DeviceCommandRequest:
    """デバイスコマンドリクエスト"""
    
    def __init__(
        self,
        device_id: str,
        command: str,
        priority: str = "NORMAL",
        timeout: float = 5.0
    ):
        self.device_id = device_id
        self.command = command
        self.priority = priority
        self.timeout = timeout
        self.timestamp = datetime.now()
    
    def __repr__(self) -> str:
        return (
            f"Request({self.device_id}:{self.command}, "
            f"priority={self.priority}, "
            f"time={self.timestamp.isoformat()})"
        )


class UnifiedDeviceController:
    """
    汎用デバイスコントローラ
    
    複数のプロトコル（IR、RF、GPIO）に対応
    すべてのデバイスを統一インターフェースで操作
    """
    
    def __init__(
        self,
        registry_file: str = "data/devices.json",
        arduino_controller=None,
        gpio_controller=None,
        rf_module=None
    ):
        """
        初期化
        """
        # デバイスレジストリ読み込み
        self.registry = DeviceRegistry(registry_file)
        
        # プロトコルハンドラの初期化
        self.handlers: Dict[str, ProtocolHandler] = {}
        
        # IR ハンドラ
        if arduino_controller:
            self.handlers["IR"] = IRHandler(arduino_controller)
        
        # GPIO ハンドラ
        if gpio_controller:
            self.handlers["GPIO"] = GPIOHandler(gpio_controller)
        
        # RF ハンドラ（スケルトン）
        if rf_module:
            self.handlers["RF"] = RFHandler(rf_module)
        else:
            self.handlers["RF"] = RFHandler()
        
        logger.info(
            f"UnifiedDeviceController initialized with "
            f"{len(self.handlers)} protocol handlers"
        )
    
    def execute_command(
        self,
        device_id: str,
        command: str,
        priority: str = "NORMAL",
        timeout: float = 5.0
    ) -> Dict[str, Any]:
        """
        デバイスコマンドを実行
        
        プロトコルを自動判定して対応するハンドラに委譲
        
        Args:
            device_id: デバイス ID (例: "ac", "pc", "ceiling")
            command: コマンド (例: "cool_26", "power_on", "on")
            priority: リクエスト優先度 ("HIGH" or "NORMAL")
            timeout: タイムアウト秒数
        
        Returns:
            実行結果（統一フォーマット）
        """
        # リクエストをログに記録
        request = DeviceCommandRequest(
            device_id=device_id,
            command=command,
            priority=priority,
            timeout=timeout
        )
        logger.info(f"Processing: {request}")
        
        # Step 1: デバイスが存在するか確認
        if not self.registry.get_device(device_id):
            return {
                "success": False,
                "device_id": device_id,
                "error": f"Device not found: {device_id}",
                "available_devices": [
                    d["device_id"]
                    for d in self.registry.list_all_devices()
                ]
            }
        
        # Step 2: デバイスが有効か確認
        if not self.registry.is_enabled(device_id):
            device = self.registry.get_device(device_id)
            return {
                "success": False,
                "device_id": device_id,
                "error": f"Device is disabled: {device_id}",
                "status": device.get("status"),
                "note": device.get("note")
            }
        
        # Step 3: プロトコルを取得
        protocol = self.registry.get_protocol(device_id)
        if not protocol:
            return {
                "success": False,
                "device_id": device_id,
                "error": f"Protocol not defined for {device_id}"
            }
        
        # Step 4: ハンドラが利用可能か確認
        if protocol not in self.handlers:
            return {
                "success": False,
                "device_id": device_id,
                "error": f"Handler not available for protocol: {protocol}",
                "protocol": protocol
            }
        
        # Step 5: コマンドデータを取得
        command_data = self.registry.get_command_data(device_id, command)
        if not command_data:
            available = list(
                self.registry.get_available_commands(device_id).keys()
            )
            return {
                "success": False,
                "device_id": device_id,
                "command": command,
                "error": f"Command not found: {command}",
                "available_commands": available
            }
        
        # Step 6: GPIO の場合、pin 情報を追加
        command_data_copy = command_data.copy()
        if protocol == "GPIO":
            device = self.registry.get_device(device_id)
            gpio_pin = device.get("gpio_pin")
            if gpio_pin is not None:
                command_data_copy["pin"] = gpio_pin
        
        # Step 7: ハンドラを実行
        handler = self.handlers[protocol]
        try:
            response = handler.send_command(
                device_id=device_id,
                command_data=command_data_copy,
                timeout=timeout
            )
            
            # HandlerResponse を辞書に変換
            result = response.to_dict() if isinstance(response, HandlerResponse) else response
            
            logger.info(
                f"Command executed: {device_id}:{command} -> "
                f"{'SUCCESS' if result['success'] else 'FAILED'}"
            )
            
            return result
        
        except Exception as e:
            logger.error(
                f"Error executing command {device_id}:{command}: {e}",
                exc_info=True
            )
            return {
                "success": False,
                "device_id": device_id,
                "command": command,
                "protocol": protocol,
                "error": str(e)
            }
    
    def list_devices(self) -> List[Dict[str, Any]]:
        """
        登録デバイス一覧を取得
        """
        return self.registry.list_all_devices()
    
    def list_commands(self, device_id: str) -> Dict[str, Any]:
        """
        デバイスの利用可能コマンド一覧を取得
        """
        device = self.registry.get_device(device_id)
        if not device:
            return {
                "success": False,
                "error": f"Device not found: {device_id}"
            }
        
        commands = self.registry.get_available_commands(device_id)
        
        return {
            "success": True,
            "device_id": device_id,
            "protocol": device.get("protocol"),
            "enabled": device.get("enabled", True),
            "commands": commands or {}
        }
    
    def get_device_status(self, device_id: str) -> Dict[str, Any]:
        """
        デバイスのステータスを取得
        """
        device = self.registry.get_device(device_id)
        if not device:
            return {
                "success": False,
                "error": f"Device not found: {device_id}"
            }
        
        protocol = device.get("protocol")
        if protocol not in self.handlers:
            return {
                "success": False,
                "error": f"Handler not available: {protocol}"
            }
        
        handler = self.handlers[protocol]
        status = handler.get_status(device_id)
        
        return {
            "success": True,
            "device_id": device_id,
            "device_name": device.get("device_name"),
            "protocol": protocol,
            "handler_status": status
        }
