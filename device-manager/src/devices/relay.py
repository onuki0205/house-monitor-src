"""
リレー制御ドライバ

GPIO経由でリレーを制御し、デジタル出力（ON/OFF）を実装
"""

import logging
import time
from typing import Optional
from src.devices.gpio import GPIO, get_gpio
from src.config import config

logger = logging.getLogger(__name__)


class Relay:
    """リレー制御クラス"""

    STATE_OFF = 0
    STATE_ON = 1

    def __init__(self, gpio_instance: GPIO, pin: int, name: str = "Relay"):
        """
        リレーを初期化

        Args:
            gpio_instance: GPIO インスタンス
            pin: リレー制御ピン番号
            name: リレー名（ログ用）

        Raises:
            ValueError: 無効なピン番号の場合
            RuntimeError: GPIO セットアップ失敗時
        """
        if not isinstance(pin, int) or pin < 0:
            raise ValueError(f"Invalid relay pin: {pin}")

        self.gpio = gpio_instance
        self.pin = pin
        self.name = name
        self.is_on = False

        # GPIO ピンをセットアップ（出力、初期状態: LOW）
        self.gpio.setup_pin(self.pin, self.gpio.OUT, initial=self.gpio.LOW)
        logger.info(f"Relay '{name}' initialized on pin {pin}")

    def on(self):
        """リレーを ON にする"""
        try:
            self.gpio.set_output(self.pin, self.gpio.HIGH)
            self.is_on = True
            logger.info(f"Relay '{self.name}' turned ON")
        except Exception as e:
            logger.error(f"Failed to turn on relay '{self.name}': {e}")
            raise

    def off(self):
        """リレーを OFF にする"""
        try:
            self.gpio.set_output(self.pin, self.gpio.LOW)
            self.is_on = False
            logger.info(f"Relay '{self.name}' turned OFF")
        except Exception as e:
            logger.error(f"Failed to turn off relay '{self.name}': {e}")
            raise

    def pulse(self, duration: float = 1.0):
        """
        リレーをパルス出力（一時的に ON して OFF に戻す）

        Args:
            duration: ON 状態の継続時間（秒）

        Raises:
            ValueError: 無効な継続時間の場合
        """
        if not isinstance(duration, (int, float)) or duration <= 0:
            raise ValueError(f"Invalid pulse duration: {duration}")

        try:
            logger.info(f"Relay '{self.name}' pulsing for {duration}s")
            self.on()
            time.sleep(duration)
            self.off()
        except Exception as e:
            logger.error(f"Failed to pulse relay '{self.name}': {e}")
            raise

    def toggle(self):
        """リレーの状態を切り替え"""
        try:
            if self.is_on:
                self.off()
            else:
                self.on()
        except Exception as e:
            logger.error(f"Failed to toggle relay '{self.name}': {e}")
            raise

    def get_state(self) -> int:
        """
        リレーの現在の状態を取得

        Returns:
            状態（ON=1 または OFF=0）
        """
        return 1 if self.is_on else 0

    def __repr__(self) -> str:
        """リレーを文字列で表現"""
        state = "ON" if self.is_on else "OFF"
        return f"Relay(name='{self.name}', pin={self.pin}, state={state})"