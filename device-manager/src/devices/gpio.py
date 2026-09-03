"""
GPIO 初期化・管理モジュール

Raspberry Pi の GPIO をセットアップし、ピン制御を抽象化
"""

import logging
from typing import Optional
from src.config import config

logger = logging.getLogger(__name__)


class GPIO:
    """GPIO 制御クラス"""

    # GPIO モード定数
    MODE_BCM = "BCM"
    MODE_BOARD = "BOARD"

    # GPIO 状態定数
    IN = "IN"
    OUT = "OUT"
    HIGH = 1
    LOW = 0

    def __init__(self, mode: str = MODE_BCM):
        """
        GPIO を初期化

        Args:
            mode: GPIO モード（"BCM" または "BOARD"）

        Raises:
            RuntimeError: GPIO モードが無効な場合
            ImportError: RPi.GPIO が利用不可の場合
        """
        if mode not in (self.MODE_BCM, self.MODE_BOARD):
            raise ValueError(f"Invalid GPIO mode: {mode}")

        self.mode = mode
        self.is_initialized = False
        self.controlled_pins = set()

        self._init_gpio()

    def _init_gpio(self):
        """GPIO ライブラリを初期化"""
        try:
            import RPi.GPIO as GPIO_LIB

            self.GPIO_LIB = GPIO_LIB

            # GPIO モードを設定
            if self.mode == self.MODE_BCM:
                self.GPIO_LIB.setmode(self.GPIO_LIB.BCM)
                logger.info("GPIO initialized with BCM mode")
            else:
                self.GPIO_LIB.setmode(self.GPIO_LIB.BOARD)
                logger.info("GPIO initialized with BOARD mode")

            # 警告を無視（既に設定されている場合）
            self.GPIO_LIB.setwarnings(False)

            self.is_initialized = True

        except ImportError:
            logger.warning(
                "RPi.GPIO not available - running in simulation mode. "
                "GPIO control will be simulated only."
            )
            self.GPIO_LIB = None
            self.is_initialized = True  # シミュレーションモードでも初期化完了

    def setup_pin(self, pin: int, direction: str, initial: int = LOW):
        """
        ピンをセットアップ

        Args:
            pin: ピン番号
            direction: 入出力方向（"IN" または "OUT"）
            initial: 初期状態（出力時のみ使用）

        Raises:
            ValueError: 無効なピン番号・方向の場合
            RuntimeError: GPIO 初期化失敗時
        """
        if not isinstance(pin, int) or pin < 0:
            raise ValueError(f"Invalid pin number: {pin}")

        if direction not in (self.IN, self.OUT):
            raise ValueError(f"Invalid direction: {direction}")

        if initial not in (self.HIGH, self.LOW):
            raise ValueError(f"Invalid initial state: {initial}")

        if not self.is_initialized:
            raise RuntimeError("GPIO is not initialized")

        try:
            if self.GPIO_LIB is None:
                # シミュレーションモード
                logger.debug(f"[SIM] Setup pin {pin} as {direction} (initial={initial})")
                self.controlled_pins.add(pin)
                return

            # 実機モード
            if direction == self.OUT:
                self.GPIO_LIB.setup(pin, self.GPIO_LIB.OUT, initial=initial)
            else:
                self.GPIO_LIB.setup(pin, self.GPIO_LIB.IN)

            self.controlled_pins.add(pin)
            logger.info(f"GPIO pin {pin} setup as {direction}")

        except RuntimeError as e:
            logger.error(f"Failed to setup GPIO pin {pin}: {e}")
            raise RuntimeError(f"GPIO pin setup failed: {e}")

    def set_output(self, pin: int, state: int):
        """
        出力ピンの状態を設定

        Args:
            pin: ピン番号
            state: 状態（HIGH=1 または LOW=0）

        Raises:
            ValueError: 無効なピン番号・状態の場合
            RuntimeError: GPIO 操作失敗時
        """
        if pin not in self.controlled_pins:
            raise ValueError(f"Pin {pin} not setup")

        if state not in (self.HIGH, self.LOW):
            raise ValueError(f"Invalid state: {state}")

        try:
            if self.GPIO_LIB is None:
                # シミュレーションモード
                state_str = "HIGH" if state == self.HIGH else "LOW"
                logger.debug(f"[SIM] Set pin {pin} to {state_str}")
                return

            # 実機モード
            self.GPIO_LIB.output(pin, state)
            state_str = "HIGH" if state == self.HIGH else "LOW"
            logger.debug(f"GPIO pin {pin} set to {state_str}")

        except RuntimeError as e:
            logger.error(f"Failed to set GPIO pin {pin}: {e}")
            raise RuntimeError(f"GPIO output failed: {e}")

    def read_input(self, pin: int) -> int:
        """
        入力ピンの状態を読み込み

        Args:
            pin: ピン番号

        Returns:
            入力状態（HIGH=1 または LOW=0）

        Raises:
            ValueError: 無効なピン番号の場合
            RuntimeError: GPIO 操作失敗時
        """
        if pin not in self.controlled_pins:
            raise ValueError(f"Pin {pin} not setup")

        try:
            if self.GPIO_LIB is None:
                # シミュレーションモード
                logger.debug(f"[SIM] Read pin {pin}")
                return self.LOW  # デフォルト値

            # 実機モード
            return self.GPIO_LIB.input(pin)

        except RuntimeError as e:
            logger.error(f"Failed to read GPIO pin {pin}: {e}")
            raise RuntimeError(f"GPIO input failed: {e}")

    def cleanup(self):
        """GPIO ピンをクリーンアップ"""
        try:
            if self.GPIO_LIB is not None:
                self.GPIO_LIB.cleanup()
                logger.info("GPIO cleaned up")
            self.is_initialized = False
            self.controlled_pins.clear()
        except RuntimeError as e:
            logger.error(f"Error during GPIO cleanup: {e}")

    def __enter__(self):
        """コンテキストマネージャーサポート"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """コンテキストマネージャーサポート"""
        self.cleanup()


# グローバル GPIO インスタンス（遅延初期化）
gpio = None

def get_gpio():
    """GPIO インスタンスを取得（遅延初期化）"""
    global gpio
    if gpio is None:
        gpio = GPIO(mode=config.GPIO_MODE)
    return gpio