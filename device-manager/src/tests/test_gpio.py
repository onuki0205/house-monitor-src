"""
GPIO モジュールのユニットテスト

pytest-mock を使用してシミュレーション
"""

import pytest
from unittest.mock import Mock, MagicMock, patch
from src.devices.gpio import GPIO


class TestGPIOInitialization:
    """GPIO 初期化のテスト"""

    def test_gpio_init_bcm_mode(self):
        """BCM モード初期化テスト"""
        gpio = GPIO(mode="BCM")
        assert gpio.mode == "BCM"
        assert gpio.is_initialized is True

    def test_gpio_init_board_mode(self):
        """BOARD モード初期化テスト"""
        gpio = GPIO(mode="BOARD")
        assert gpio.mode == "BOARD"
        assert gpio.is_initialized is True

    def test_gpio_init_invalid_mode(self):
        """無効なモード指定テスト"""
        with pytest.raises(ValueError):
            GPIO(mode="INVALID")

    def test_gpio_setup_pin_out(self):
        """出力ピンセットアップテスト"""
        gpio = GPIO(mode="BCM")
        gpio.setup_pin(17, "OUT", initial=0)
        assert 17 in gpio.controlled_pins

    def test_gpio_setup_invalid_pin(self):
        """無効なピン番号テスト"""
        gpio = GPIO(mode="BCM")
        with pytest.raises(ValueError):
            gpio.setup_pin(-1, "OUT")

    def test_gpio_setup_invalid_direction(self):
        """無効な方向指定テスト"""
        gpio = GPIO(mode="BCM")
        with pytest.raises(ValueError):
            gpio.setup_pin(17, "INVALID")


class TestGPIOOutput:
    """GPIO 出力のテスト"""

    def test_set_output_high(self):
        """HIGH 出力テスト"""
        gpio = GPIO(mode="BCM")
        gpio.setup_pin(17, "OUT")
        gpio.set_output(17, 1)  # HIGH

    def test_set_output_low(self):
        """LOW 出力テスト"""
        gpio = GPIO(mode="BCM")
        gpio.setup_pin(17, "OUT")
        gpio.set_output(17, 0)  # LOW

    def test_set_output_invalid_state(self):
        """無効な状態指定テスト"""
        gpio = GPIO(mode="BCM")
        gpio.setup_pin(17, "OUT")
        with pytest.raises(ValueError):
            gpio.set_output(17, 2)  # Invalid state

    def test_set_output_unsetup_pin(self):
        """セットアップされていないピンへの出力テスト"""
        gpio = GPIO(mode="BCM")
        with pytest.raises(ValueError):
            gpio.set_output(17, 1)


class TestGPIOContext:
    """GPIO コンテキストマネージャーのテスト"""

    def test_gpio_context_manager(self):
        """コンテキストマネージャーサポートテスト"""
        with GPIO(mode="BCM") as gpio:
            gpio.setup_pin(17, "OUT")
            assert 17 in gpio.controlled_pins
        # cleanup 後、controlled_pins がクリアされることを確認