"""
WoL モジュールのユニットテスト
"""

import pytest
from src.devices.wol import WakeOnLAN


class TestWoLInitialization:
    """WoL 初期化のテスト"""

    def test_wol_init_valid_mac(self):
        """有効な MAC アドレスでの初期化テスト"""
        wol = WakeOnLAN(mac_address="AA:BB:CC:DD:EE:FF")
        assert wol.mac_address == "AA:BB:CC:DD:EE:FF"

    def test_wol_init_lowercase_mac(self):
        """小文字 MAC アドレスの正規化テスト"""
        wol = WakeOnLAN(mac_address="aa:bb:cc:dd:ee:ff")
        assert wol.mac_address == "AA:BB:CC:DD:EE:FF"

    def test_wol_init_no_separator_mac(self):
        """セパレータなし MAC アドレスの正規化テスト"""
        wol = WakeOnLAN(mac_address="aabbccddeeff")
        assert wol.mac_address == "AA:BB:CC:DD:EE:FF"

    def test_wol_init_dash_separator_mac(self):
        """ダッシュセパレータ MAC アドレスの変換テスト"""
        wol = WakeOnLAN(mac_address="AA-BB-CC-DD-EE-FF")
        assert wol.mac_address == "AA:BB:CC:DD:EE:FF"

    def test_wol_init_invalid_mac(self):
        """無効な MAC アドレステスト"""
        with pytest.raises(ValueError):
            WakeOnLAN(mac_address="invalid:mac:address")

    def test_wol_init_invalid_mac_short(self):
        """短すぎる MAC アドレステスト"""
        with pytest.raises(ValueError):
            WakeOnLAN(mac_address="AA:BB:CC:DD:EE")


class TestWoLMagicPacket:
    """WoL マジックパケット生成のテスト"""

    def test_magic_packet_format(self):
        """マジックパケットフォーマットテスト"""
        wol = WakeOnLAN(mac_address="AA:BB:CC:DD:EE:FF")
        packet = wol.generate_magic_packet()

        # パケットサイズチェック: 6 + 6*16 = 102 バイト
        assert len(packet) == 102

        # プリフィックスチェック: FF×6
        assert packet[:6] == b"\xff" * 6

        # MAC アドレス繰り返しチェック
        mac_bytes = bytes.fromhex("AABBCCDDEEFF")
        assert packet[6:] == mac_bytes * 16

    def test_magic_packet_different_macs(self):
        """異なる MAC アドレスでのマジックパケットテスト"""
        wol1 = WakeOnLAN(mac_address="AA:BB:CC:DD:EE:FF")
        wol2 = WakeOnLAN(mac_address="11:22:33:44:55:66")

        packet1 = wol1.generate_magic_packet()
        packet2 = wol2.generate_magic_packet()

        # パケットが異なることを確認
        assert packet1 != packet2
        # プリフィックスは同じ
        assert packet1[:6] == packet2[:6]
