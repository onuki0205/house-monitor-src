"""
PC 制御デバイスのユニットテスト
"""

import pytest
from unittest.mock import MagicMock, patch
from src.devices.pc_controller import PCController


class TestPCControllerInitialization:
    """PC コントローラ初期化のテスト"""

    @patch('src.devices.pc_controller.Relay')
    @patch('src.devices.pc_controller.get_gpio')
    def test_pc_controller_init(self, mock_get_gpio, mock_relay):
        """PC コントローラ初期化テスト"""
        mock_get_gpio.return_value = MagicMock()
        mock_relay.return_value = MagicMock()
        pc = PCController()
        assert pc.DEVICE_ID == "pc-001"
        assert pc.is_powered_on is False


class TestPCControllerCommands:
    """PC コントローラコマンドのテスト"""

    @patch('src.devices.pc_controller.Relay')
    @patch('src.devices.pc_controller.get_gpio')
    def test_pc_power_on_command(self, mock_get_gpio, mock_relay):
        """PC 電源 ON コマンドテスト"""
        mock_get_gpio.return_value = MagicMock()
        mock_relay.return_value = MagicMock()
        pc = PCController()
        result = pc.send_command("on")
        assert result["success"] is True
        assert result["action"] == "power_on"
        assert result["status"] == "success"

    @patch('src.devices.pc_controller.Relay')
    @patch('src.devices.pc_controller.get_gpio')
    def test_pc_power_off_command(self, mock_get_gpio, mock_relay):
        """PC 電源 OFF コマンドテスト"""
        mock_get_gpio.return_value = MagicMock()
        mock_relay.return_value = MagicMock()
        pc = PCController()
        result = pc.send_command("off")
        assert result["success"] is True
        assert result["action"] == "power_off"
        assert result["status"] == "success"

    @patch('src.devices.pc_controller.Relay')
    @patch('src.devices.pc_controller.get_gpio')
    def test_pc_force_shutdown_command(self, mock_get_gpio, mock_relay):
        """PC 強制シャットダウンコマンドテスト"""
        mock_get_gpio.return_value = MagicMock()
        mock_relay.return_value = MagicMock()
        pc = PCController()
        result = pc.send_command("force_shutdown")
        assert result["success"] is True
        assert result["action"] == "force_shutdown"

    @patch('src.devices.pc_controller.Relay')
    @patch('src.devices.pc_controller.get_gpio')
    def test_pc_status_command(self, mock_get_gpio, mock_relay):
        """PC ステータスコマンドテスト"""
        mock_get_gpio.return_value = MagicMock()
        mock_relay.return_value = MagicMock()
        pc = PCController()
        result = pc.send_command("status")
        assert "device_id" in result
        assert result["device_id"] == "pc-001"

    @patch('src.devices.pc_controller.Relay')
    @patch('src.devices.pc_controller.get_gpio')
    def test_pc_unknown_command(self, mock_get_gpio, mock_relay):
        """不明なコマンドテスト"""
        mock_get_gpio.return_value = MagicMock()
        mock_relay.return_value = MagicMock()
        pc = PCController()
        result = pc.send_command("unknown_command")
        assert result["success"] is False
        assert result["status"] == "error"