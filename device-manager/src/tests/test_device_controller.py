"""
Unified Device Controller Unit Tests
"""

import unittest
import json
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from src.devices.device_controller import UnifiedDeviceController
from src.devices.device_registry import DeviceRegistry
from src.devices.base_handler import CommandResult


class TestDeviceRegistry(unittest.TestCase):
    """DeviceRegistry のテスト"""
    
    def setUp(self):
        # テンポラリレジストリファイルを作成
        self.temp_file = tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.json',
            delete=False,
            encoding='utf-8'
        )
        
        test_data = {
            "ac": {
                "device_name": "Test AC",
                "protocol": "IR",
                "enabled": True,
                "signals": {
                    "cool_26": {"code": "0x123", "bits": 32}
                }
            },
            "disabled": {
                "device_name": "Disabled Device",
                "protocol": "IR",
                "enabled": False,
                "signals": {}
            }
        }
        
        json.dump(test_data, self.temp_file)
        self.temp_file.close()
        
        self.registry = DeviceRegistry(self.temp_file.name)
    
    def tearDown(self):
        Path(self.temp_file.name).unlink()
    
    def test_get_device(self):
        """デバイス取得テスト"""
        device = self.registry.get_device("ac")
        self.assertIsNotNone(device)
        self.assertEqual(device["device_name"], "Test AC")
    
    def test_get_protocol(self):
        """プロトコル取得テスト"""
        protocol = self.registry.get_protocol("ac")
        self.assertEqual(protocol, "IR")
    
    def test_is_enabled(self):
        """有効状態確認テスト"""
        self.assertTrue(self.registry.is_enabled("ac"))
        self.assertFalse(self.registry.is_enabled("disabled"))
        self.assertFalse(self.registry.is_enabled("nonexistent"))
    
    def test_get_available_commands(self):
        """利用可能コマンド取得テスト"""
        commands = self.registry.get_available_commands("ac")
        self.assertIn("cool_26", commands)
    
    def test_get_command_data(self):
        """コマンドデータ取得テスト"""
        cmd_data = self.registry.get_command_data("ac", "cool_26")
        self.assertEqual(cmd_data["code"], "0x123")
    
    def test_list_all_devices(self):
        """全デバイス一覧テスト"""
        devices = self.registry.list_all_devices()
        self.assertEqual(len(devices), 2)
        device_ids = [d["device_id"] for d in devices]
        self.assertIn("ac", device_ids)


class TestUnifiedDeviceController(unittest.TestCase):
    """UnifiedDeviceController のテスト"""
    
    def setUp(self):
        # テンポラリレジストリファイルを作成
        self.temp_file = tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.json',
            delete=False,
            encoding='utf-8'
        )
        
        test_data = {
            "ac": {
                "device_name": "Test AC",
                "protocol": "IR",
                "enabled": True,
                "signals": {
                    "cool_26": {"code": "0x123", "bits": 32}
                }
            },
            "pc": {
                "device_name": "Test PC",
                "protocol": "GPIO",
                "enabled": True,
                "gpio_pin": 17,
                "signals": {
                    "power_on": {"state": "HIGH", "duration": 1.0}
                }
            },
            "disabled": {
                "device_name": "Disabled",
                "protocol": "IR",
                "enabled": False,
                "signals": {}
            }
        }
        
        json.dump(test_data, self.temp_file)
        self.temp_file.close()
        
        # モックコントローラ
        self.mock_arduino = Mock()
        self.mock_gpio = Mock()
        
        self.controller = UnifiedDeviceController(
            registry_file=self.temp_file.name,
            arduino_controller=self.mock_arduino,
            gpio_controller=self.mock_gpio
        )
    
    def tearDown(self):
        Path(self.temp_file.name).unlink()
    
    def test_list_devices(self):
        """デバイス一覧取得テスト"""
        devices = self.controller.list_devices()
        self.assertEqual(len(devices), 3)
        device_ids = [d["device_id"] for d in devices]
        self.assertIn("ac", device_ids)
        self.assertIn("pc", device_ids)
    
    def test_execute_command_ir_success(self):
        """IR コマンド実行成功テスト"""
        self.mock_arduino.read_response.return_value = "OK"
        
        result = self.controller.execute_command("ac", "cool_26")
        
        self.assertTrue(result.get("success", False))
        self.assertEqual(result.get("device_id"), "ac")
    
    def test_execute_command_gpio_success(self):
        """GPIO コマンド実行成功テスト"""
        result = self.controller.execute_command("pc", "power_on")
        
        self.assertTrue(result.get("success", False))
        self.assertEqual(result.get("device_id"), "pc")
    
    def test_execute_command_device_not_found(self):
        """デバイス未検出エラーテスト"""
        result = self.controller.execute_command("unknown", "cmd")
        
        self.assertFalse(result.get("success"))
        self.assertIn("not found", result.get("error", "").lower())
    
    def test_execute_command_device_disabled(self):
        """デバイス無効エラーテスト"""
        result = self.controller.execute_command("disabled", "cmd")
        
        self.assertFalse(result.get("success"))
        self.assertIn("disabled", result.get("error", "").lower())
    
    def test_execute_command_command_not_found(self):
        """コマンド未検出エラーテスト"""
        result = self.controller.execute_command("ac", "unknown_cmd")
        
        self.assertFalse(result.get("success"))
        self.assertIn("not found", result.get("error", "").lower())
        self.assertIn("cool_26", result.get("available_commands", []))
    
    def test_list_commands(self):
        """コマンド一覧取得テスト"""
        result = self.controller.list_commands("ac")
        
        self.assertTrue(result.get("success"))
        self.assertIn("cool_26", result.get("commands", {}))
    
    def test_get_device_status(self):
        """デバイスステータス取得テスト"""
        result = self.controller.get_device_status("ac")
        
        self.assertTrue(result.get("success"))
        self.assertEqual(result.get("protocol"), "IR")


if __name__ == "__main__":
    unittest.main()
