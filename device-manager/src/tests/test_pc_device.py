"""
PC 統合デバイスのユニットテスト
"""

import pytest
from unittest.mock import MagicMock, patch
from src.devices.pc_device import PCDevice


class TestPCDeviceInitialization:
    """PC デバイス初期化のテスト"""

    @patch("src.devices.pc_device.PCController")
    @patch("src.devices.pc_device.WoLController")
    def test_pc_device_hybrid_init(self, mock_wol_controller, mock_pc_controller):
        """ハイブリッドモード初期化テスト"""
        mock_wol_controller.return_value = MagicMock()
        mock_pc_controller.return_value = MagicMock()

        device = PCDevice(method="hybrid")
        assert device.method == "hybrid"
        assert device.pc_controller is not None
        assert device.wol_controller is not None

    @patch("src.devices.pc_device.PCController")
    def test_pc_device_relay_init(self, mock_pc_controller):
        """リレーモード初期化テスト"""
        mock_pc_controller.return_value = MagicMock()

        device = PCDevice(method="relay")
        assert device.method == "relay"
        assert device.pc_controller is not None

    @patch("src.devices.pc_device.WoLController")
    def test_pc_device_wol_init(self, mock_wol_controller):
        """WoL モード初期化テスト"""
        mock_wol_controller.return_value = MagicMock()

        device = PCDevice(method="wol")
        assert device.method == "wol"
        assert device.wol_controller is not None

    def test_pc_device_invalid_method(self):
        """無効なモード指定テスト"""
        with pytest.raises(ValueError):
            PCDevice(method="invalid")


class TestPCDeviceCommands:
    """PC デバイスコマンドのテスト"""

    @patch("src.devices.pc_device.PCController")
    @patch("src.devices.pc_device.WoLController")
    def test_pc_device_power_on_wol_success(
        self, mock_wol_controller, mock_pc_controller
    ):
        """ハイブリッド電源 ON（WoL 成功）テスト"""
        mock_wol_instance = MagicMock()
        mock_wol_instance.power_on_via_wol.return_value = {"success": True}
        mock_wol_controller.return_value = mock_wol_instance

        mock_pc_instance = MagicMock()
        mock_pc_controller.return_value = mock_pc_instance

        device = PCDevice(method="hybrid")
        result = device.power_on()

        assert result["success"] is True

    @patch("src.devices.pc_device.PCController")
    @patch("src.devices.pc_device.WoLController")
    def test_pc_device_status(self, mock_wol_controller, mock_pc_controller):
        """PC デバイスステータステスト"""
        mock_wol_instance = MagicMock()
        mock_wol_controller.return_value = mock_wol_instance

        mock_pc_instance = MagicMock()
        mock_pc_controller.return_value = mock_pc_instance

        device = PCDevice(method="hybrid")
        status = device.get_status()

        assert "device_id" in status
        assert status["control_method"] == "hybrid"
