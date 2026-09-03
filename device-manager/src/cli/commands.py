"""
Command Parser - CLI コマンド定義と検証
"""

import argparse
import logging
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


class DeviceCLICommand:
    """
    デバイス CLI コマンド定義
    """
    
    def __init__(self):
        self.parser = self._create_parser()
    
    def _create_parser(self) -> argparse.ArgumentParser:
        """
        引数パーサーを構築
        """
        parser = argparse.ArgumentParser(
            prog="device-cli",
            description="Unified Device Controller CLI",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  python -m src.cli list
  python -m src.cli list ac
  python -m src.cli send ac cool_26
  python -m src.cli send pc power_on
            """
        )
        
        # サブコマンド
        subparsers = parser.add_subparsers(
            dest="command",
            help="Available commands"
        )
        
        # ===== list コマンド =====
        list_parser = subparsers.add_parser(
            "list",
            help="List devices or commands"
        )
        list_parser.add_argument(
            "device_id",
            nargs="?",
            default=None,
            help="Device ID (optional). If provided, list commands for that device"
        )
        list_parser.add_argument(
            "--json",
            action="store_true",
            help="Output in JSON format"
        )
        
        # ===== send コマンド =====
        send_parser = subparsers.add_parser(
            "send",
            help="Send a command to a device"
        )
        send_parser.add_argument(
            "device_id",
            help="Device ID (e.g., 'ac', 'pc', 'ceiling')"
        )
        send_parser.add_argument(
            "command",
            help="Command name (e.g., 'cool_26', 'power_on')"
        )
        send_parser.add_argument(
            "--priority",
            choices=["HIGH", "NORMAL"],
            default="NORMAL",
            help="Request priority (default: NORMAL)"
        )
        send_parser.add_argument(
            "--timeout",
            type=float,
            default=5.0,
            help="Timeout in seconds (default: 5.0)"
        )
        send_parser.add_argument(
            "--json",
            action="store_true",
            help="Output in JSON format"
        )
        
        return parser
    
    def parse_args(self, args: Optional[list] = None) -> argparse.Namespace:
        """
        コマンドライン引数をパース
        """
        return self.parser.parse_args(args)
