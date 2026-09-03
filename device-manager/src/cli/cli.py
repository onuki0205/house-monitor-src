"""
Unified Device Controller - CLI Interface
"""

import sys
import json
import logging
from typing import Dict, Any, List, Optional

from .commands import DeviceCLICommand
from .socket_client import SocketClient

# ロギング設定
logging.basicConfig(
    level=logging.INFO,
    format='%(message)s'
)
logger = logging.getLogger(__name__)


class DeviceCLI:
    """
    デバイスコントローラ CLI
    """
    
    def __init__(self, socket_path: str = "/tmp/device_controller.sock"):
        """
        初期化
        """
        self.command_parser = DeviceCLICommand()
        self.client = SocketClient(socket_path=socket_path)
    
    def run(self, args: Optional[List[str]] = None) -> int:
        """
        CLI を実行
        """
        try:
            # 引数をパース
            parsed = self.command_parser.parse_args(args)
            
            # コマンドに応じて処理
            if parsed.command == "list":
                return self._handle_list(parsed)
            elif parsed.command == "send":
                return self._handle_send(parsed)
            else:
                self.command_parser.parser.print_help()
                return 1
        
        except KeyboardInterrupt:
            print("\n✗ Interrupted by user")
            return 130
        except Exception as e:
            print(f"✗ Error: {e}")
            return 1
    
    def _handle_list(self, args) -> int:
        """
        list コマンドを処理
        """
        if args.device_id is None:
            # デバイス一覧表示
            response = self.client.list_devices()
            
            if not response.get("success", False):
                print(f"✗ Error: {response.get('error')}")
                return 1
            
            devices = response.get("devices", [])
            
            if args.json:
                print(json.dumps(devices, ensure_ascii=False, indent=2))
            else:
                self._print_devices_table(devices)
            
            return 0
        
        else:
            # 特定デバイスのコマンド一覧表示
            response = self.client.list_commands(args.device_id)
            
            if not response.get("success", False):
                print(f"✗ Error: {response.get('error')}")
                return 1
            
            if args.json:
                print(json.dumps(response, ensure_ascii=False, indent=2))
            else:
                self._print_device_commands(response)
            
            return 0
    
    def _handle_send(self, args) -> int:
        """
        send コマンドを処理
        """
        response = self.client.send_request(
            device_id=args.device_id,
            command=args.command,
            priority=args.priority,
            timeout=args.timeout
        )
        
        if args.json:
            print(json.dumps(response, ensure_ascii=False, indent=2))
        else:
            self._print_command_result(response)
        
        return 0 if response.get("success", False) else 1
    
    def _print_devices_table(self, devices: List[Dict[str, Any]]) -> None:
        """
        デバイス一覧をテーブル形式で表示
        """
        print("\n📱 Registered Devices:")
        print("-" * 70)
        
        for device in devices:
            device_id = device.get("device_id", "?")
            name = device.get("name", "?")
            protocol = device.get("protocol", "?")
            enabled = device.get("enabled", True)
            status = device.get("status", "?")
            
            status_mark = "✓" if enabled else "✗"
            
            print(f"{status_mark} {device_id:10} | {name:25} | {protocol:5} | {status}")
        
        print("-" * 70)
        print(f"Total: {len(devices)} device(s)\n")
    
    def _print_device_commands(
        self,
        response: Dict[str, Any]
    ) -> None:
        """
        デバイスのコマンド一覧を表示
        """
        device_id = response.get("device_id", "?")
        protocol = response.get("protocol", "?")
        commands = response.get("commands", {})
        enabled = response.get("enabled", True)
        
        status_mark = "✓" if enabled else "✗"
        
        print(f"\n📋 Commands for {device_id} ({protocol}) {status_mark}:")
        print("-" * 70)
        
        if not commands:
            print("(no commands available)")
        else:
            for cmd_name, cmd_info in commands.items():
                description = cmd_info.get("description", "")
                print(f"  • {cmd_name:20} : {description}")
        
        print("-" * 70)
        print(f"Usage: python -m src.cli send {device_id} <command>\n")
    
    def _print_command_result(self, response: Dict[str, Any]) -> None:
        """
        コマンド実行結果を表示
        """
        success = response.get("success", False)
        device_id = response.get("device_id", "?")
        message = response.get("message", "")
        error = response.get("error")
        
        if success:
            print(f"\n✓ Success: {message}")
        else:
            print(f"\n✗ Failed: {error or message}")
        
        print()


def main() -> int:
    """
    エントリーポイント
    """
    cli = DeviceCLI()
    return cli.run()


if __name__ == "__main__":
    sys.exit(main())
