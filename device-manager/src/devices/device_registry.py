"""
Device Registry - デバイス定義管理

devices.json から デバイス定義を読み込んで管理
"""

import json
import logging
from typing import Dict, List, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class DeviceRegistry:
    """
    デバイスレジストリ
    
    devices.json からデバイス定義を読み込んで管理
    """
    
    def __init__(self, registry_file: str = "data/devices.json"):
        """
        初期化
        
        Args:
            registry_file: devices.json ファイルパス
        """
        self.registry_file = Path(registry_file)
        self.devices: Dict[str, Dict[str, Any]] = {}
        self._load_registry()
    
    def _load_registry(self) -> None:
        """
        devices.json から デバイス定義を読み込み
        """
        try:
            if not self.registry_file.exists():
                raise FileNotFoundError(
                    f"Registry file not found: {self.registry_file}"
                )
            
            with open(self.registry_file, 'r', encoding='utf-8') as f:
                self.devices = json.load(f)
            
            logger.info(
                f"Device registry loaded: "
                f"{len(self.devices)} devices found"
            )
            
            # ロード結果ログ
            for device_id, device in self.devices.items():
                protocol = device.get("protocol", "UNKNOWN")
                enabled = device.get("enabled", True)
                status = "✓" if enabled else "✗"
                logger.info(
                    f"  {status} {device_id}: "
                    f"{device.get('device_name')} ({protocol})"
                )
        
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse registry JSON: {e}")
            raise
        
        except Exception as e:
            logger.error(f"Failed to load device registry: {e}")
            raise
    
    def get_device(self, device_id: str) -> Optional[Dict[str, Any]]:
        """
        デバイス定義を取得
        
        Args:
            device_id: デバイス ID
        
        Returns:
            デバイス定義（見つからない場合は None）
        """
        return self.devices.get(device_id)
    
    def get_protocol(self, device_id: str) -> Optional[str]:
        """
        デバイスが使用するプロトコルを取得
        """
        device = self.get_device(device_id)
        if device:
            return device.get("protocol")
        return None
    
    def is_enabled(self, device_id: str) -> bool:
        """
        デバイスが有効か確認
        """
        device = self.get_device(device_id)
        if device is None:
            return False
        return device.get("enabled", True)
    
    def get_available_commands(
        self,
        device_id: str
    ) -> Optional[Dict[str, Dict[str, Any]]]:
        """
        デバイスの利用可能コマンド一覧を取得
        """
        device = self.get_device(device_id)
        if device:
            return device.get("signals", {})
        return None
    
    def get_command_data(
        self,
        device_id: str,
        command: str
    ) -> Optional[Dict[str, Any]]:
        """
        特定コマンドのデータを取得
        """
        commands = self.get_available_commands(device_id)
        if commands:
            return commands.get(command)
        return None
    
    def list_all_devices(self) -> List[Dict[str, Any]]:
        """
        すべてのデバイス情報を取得
        """
        result = []
        for device_id, device in self.devices.items():
            result.append({
                "device_id": device_id,
                "name": device.get("device_name"),
                "protocol": device.get("protocol"),
                "enabled": device.get("enabled", True),
                "status": device.get("status", "OK")
            })
        return result
    
    def list_by_protocol(
        self,
        protocol: str
    ) -> List[str]:
        """
        プロトコル別にデバイスを一覧
        """
        return [
            device_id
            for device_id, device in self.devices.items()
            if device.get("protocol") == protocol
        ]
