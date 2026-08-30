"""
REST API クライアント

Node.js バックエンドの REST API エンドポイントと通信
"""

from typing import Optional, Dict, Any
import requests
from requests.exceptions import RequestException, Timeout
from src.config.config import config


class APIClient:
    """REST API クライアント"""

    def __init__(self, base_url: Optional[str] = None):
        """
        初期化

        Args:
            base_url: API サーバーの URL（デフォルト: config から読み込み）
        """
        self.base_url = base_url or config.API_BASE_URL
        self.timeout = 10  # リクエストタイムアウト（秒）

    def _request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        HTTP リクエストを送信

        Args:
            method: HTTP メソッド（GET, POST, PUT, DELETE）
            endpoint: API エンドポイント（/devices など）
            data: リクエストボディ（JSON）
            params: クエリパラメータ

        Returns:
            レスポンス JSON

        Raises:
            RequestException: リクエスト失敗時
        """
        url = f"{self.base_url}{endpoint}"

        try:
            if method == "GET":
                response = requests.get(url, params=params, timeout=self.timeout)
            elif method == "POST":
                response = requests.post(url, json=data, params=params, timeout=self.timeout)
            elif method == "PUT":
                response = requests.put(url, json=data, params=params, timeout=self.timeout)
            elif method == "DELETE":
                response = requests.delete(url, params=params, timeout=self.timeout)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            response.raise_for_status()
            return response.json()

        except Timeout:
            raise RequestException(f"Request timeout to {url}")
        except RequestException as e:
            raise RequestException(f"API request failed: {e}")

    def get_devices(self) -> Dict[str, Any]:
        """
        デバイス一覧を取得

        Returns:
            デバイス一覧
        """
        return self._request("GET", "/devices")

    def get_device(self, device_id: str) -> Dict[str, Any]:
        """
        指定デバイスの情報を取得

        Args:
            device_id: デバイス ID

        Returns:
            デバイス情報
        """
        return self._request("GET", f"/devices/{device_id}")

    def send_control_command(
        self, device_id: str, command: str, value: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        デバイスに制御コマンドを送信

        Args:
            device_id: デバイス ID
            command: コマンド（"on", "off" など）
            value: コマンド値（オプション）

        Returns:
            コマンド送信結果
        """
        data = {"command": command}
        if value is not None:
            data["value"] = value

        return self._request("POST", f"/devices/{device_id}/control", data=data)

    def get_command_status(self, command_id: str) -> Dict[str, Any]:
        """
        コマンド実行ステータスを取得

        Args:
            command_id: コマンド ID

        Returns:
            コマンドステータス
        """
        return self._request("GET", f"/commands/{command_id}")

    def health_check(self) -> bool:
        """
        API サーバーのヘルスチェック

        Returns:
            True: サーバー正常、False: サーバー異常
        """
        try:
            response = self._request("GET", "/health")
            return response.get("status") == "ok"
        except RequestException:
            return False


# グローバル API クライアントインスタンス
api_client = APIClient()