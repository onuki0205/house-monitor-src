"""
リレー制御モジュールのユニットテスト
"""

import pytest
from unittest.mock import Mock, MagicMock, patch
import time
from src.devices.relay import Relay
from src.devices.gpio import GPIO


class TestRelayInitialization:
    """リレー初期化のテスト"""

    def test_relay_init(self):
        """リレー初期化テスト"""
        gpio = GPIO(mode="BCM")
        relay = Relay(gpio, pin=17, name="Test Relay")
        assert relay.pin == 17
        assert relay.name == "Test Relay"
        assert relay.is_on is False

    def test_relay_init_invalid_pin(self):
        """無効なピン番号テスト"""
        gpio = GPIO(mode="BCM")
        with pytest.raises(ValueError):
            Relay(gpio, pin=-1)


class TestRelayControl:
    """リレー制御のテスト"""

    def test_relay_on(self):
        """リレー ON テスト"""
        gpio = GPIO(mode="BCM")
        relay = Relay(gpio, pin=17)
        relay.on()
        assert relay.is_on is True

    def test_relay_off(self):
        """リレー OFF テスト"""
        gpio = GPIO(mode="BCM")
        relay = Relay(gpio, pin=17)
        relay.on()
        relay.off()
        assert relay.is_on is False

    def test_relay_toggle_on_to_off(self):
        """リレー切り替え（ON→OFF）テスト"""
        gpio = GPIO(mode="BCM")
        relay = Relay(gpio, pin=17)
        relay.on()
        relay.toggle()
        assert relay.is_on is False

    def test_relay_toggle_off_to_on(self):
        """リレー切り替え（OFF→ON）テスト"""
        gpio = GPIO(mode="BCM")
        relay = Relay(gpio, pin=17)
        relay.toggle()
        assert relay.is_on is True

    def test_relay_get_state(self):
        """リレー状態取得テスト"""
        gpio = GPIO(mode="BCM")
        relay = Relay(gpio, pin=17)
        assert relay.get_state() == 0
        relay.on()
        assert relay.get_state() == 1

    def test_relay_pulse(self):
        """リレーパルステスト"""
        gpio = GPIO(mode="BCM")
        relay = Relay(gpio, pin=17)
        relay.pulse(duration=0.1)
        assert relay.is_on is False

    def test_relay_pulse_invalid_duration(self):
        """無効なパルス時間テスト"""
        gpio = GPIO(mode="BCM")
        relay = Relay(gpio, pin=17)
        with pytest.raises(ValueError):
            relay.pulse(duration=-1)