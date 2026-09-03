"""
WoL コントローラのユニットテスト
"""

import pytest
from unittest.mock import MagicMock, patch
from src.devices.wol_controller import WoLController


class TestWoLControllerInitialization:
    """WoL コントローラ初期化のテスト"""

    @patch("src.devices.wol_controller.WakeOnLAN")
    def test_wol_controller_init(self, mock_wol):
        """WoL コントローラ初期化テスト"""
        mock_wol.return_value = MagicMock()
        controller = WoLController(mac_address="AA:BB:CC:DD:EE:FF")
        assert controller.mac_address == "AA:BB:CC:DD:EE:FF"
        assert controller.DEVICE_ID == "pc-wol-001"

    @patch("src.devices.wol_controller.WakeOnLAN")
    def test_wol_controller_init_no_mac(self, mock_wol):
        """MAC アドレスなし初期化テスト"""
        mock_wol.side_effect = ValueError("Invalid MAC")
        with pytest.raises(ValueError):
            WoLController(mac_address="invalid")


class TestWoLControllerCommands:
    """WoL コントローラコマンドのテスト"""

    @patch("src.devices.wol_controller.WakeOnLAN")
    def test_wol_power_on_success(self, mock_wol):
        """WoL 電源 ON コマンドテスト（成功）"""
        mock_wol_instance = MagicMock()
        mock_wol_instance.send.return_value = True
        mock_wol.return_value = mock_wol_instance

        controller = WoLController(mac_address="AA:BB:CC:DD:EE:FF")
        result = controller.power_on_via_wol()

        assert result["success"] is True
        assert result["action"] == "wol_power_on"
        assert result["status"] == "success"

    @patch("src.devices.wol_controller.WakeOnLAN")
    def test_wol_power_on_failure(self, mock_wol):
        """WoL 電源 ON コマンドテスト（失敗）"""
        mock_wol_instance = MagicMock()
        mock_wol_instance.send.side_effect = RuntimeError("Socket error")
        mock_wol.return_value = mock_wol_instance

        controller = WoLController(mac_address="AA:BB:CC:DD:EE:FF")
        result = controller.power_on_via_wol()

        assert result["success"] is False
        assert result["status"] == "error"

    @patch("src.devices.wol_controller.WakeOnLAN")
    def test_wol_get_status(self, mock_wol):
        """WoL ステータスコマンドテスト"""
        mock_wol_instance = MagicMock()
        mock_wol.return_value = mock_wol_instance

        controller = WoLController(mac_address="AA:BB:CC:DD:EE:FF")
        status = controller.get_status()

        assert "device_id" in status
        assert status["mac_address"] == "AA:BB:CC:DD:EE:FF"
