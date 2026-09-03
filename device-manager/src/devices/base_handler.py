"""
Protocol Handler - 基本クラス定義

すべてのプロトコルハンドラが実装する抽象基底クラス
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class CommandResult(Enum):
    """コマンド実行結果ステータス"""
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    TIMEOUT = "TIMEOUT"
    INVALID_COMMAND = "INVALID_COMMAND"
    DEVICE_NOT_FOUND = "DEVICE_NOT_FOUND"
    NOT_IMPLEMENTED = "NOT_IMPLEMENTED"


@dataclass
class HandlerResponse:
    """ハンドラの統一応答形式"""
    success: bool
    device_id: str
    protocol: str
    message: str
    result_code: CommandResult
    error: Optional[str] = None
    details: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "device_id": self.device_id,
            "protocol": self.protocol,
            "message": self.message,
            "result_code": self.result_code.value,
            "error": self.error,
            "details": self.details or {}
        }


class ProtocolHandler(ABC):
    """
    プロトコルハンドラの基本クラス
    
    すべてのプロトコル（IR、RF、GPIO など）が実装する
    共通インターフェース
    """
    
    @abstractmethod
    def send_command(
        self,
        device_id: str,
        command_data: Dict[str, Any],
        timeout: float = 5.0
    ) -> HandlerResponse:
        """
        コマンドを送信
        
        Args:
            device_id: デバイス ID
            command_data: コマンド固有のデータ
            timeout: タイムアウト秒数
        
        Returns:
            実行結果
        """
        pass
    
    @abstractmethod
    def get_status(self, device_id: str) -> Dict[str, Any]:
        """
        デバイスのステータスを取得
        
        Args:
            device_id: デバイス ID
        
        Returns:
            ステータス情報
        """
        pass
    
    @abstractmethod
    def validate_command(
        self,
        device_id: str,
        command: str
    ) -> bool:
        """
        コマンドが有効か検証
        
        Args:
            device_id: デバイス ID
            command: コマンド文字列
        
        Returns:
            有効な場合 True
        """
        pass
