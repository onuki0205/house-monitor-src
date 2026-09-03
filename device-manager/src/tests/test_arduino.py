"""
Arduino シリアル通信ドライバのテストスイート

unittest.mock を使用して シリアルポートをモック
実際のハードウェアなしでテスト可能
"""

import pytest
from unittest.mock import MagicMock, patch

from src.devices.arduino import ArduinoController


class TestArduinoInitialization:
    """Arduino ドライバの初期化テスト"""

    def test_arduino_init_valid_parameters(self):
        """有効なパラメータでの初期化"""
        arduino = ArduinoController(port="/dev/ttyUSB0", baudrate=9600, timeout=1.0)

        assert arduino.port == "/dev/ttyUSB0"
        assert arduino.baudrate == 9600
        assert arduino.timeout == 1.0
        assert arduino.name == "Arduino"
        assert not arduino.is_connected

    def test_arduino_init_custom_name(self):
        """カスタム名での初期化"""
        arduino = ArduinoController(
            port="COM3", baudrate=115200, timeout=2.0, name="Arduino_IR"
        )

        assert arduino.port == "COM3"
        assert arduino.name == "Arduino_IR"
        assert arduino.baudrate == 115200

    def test_arduino_init_invalid_port(self):
        """無効なポートで初期化失敗"""
        with pytest.raises(ValueError):
            ArduinoController(port="", baudrate=9600)

    def test_arduino_init_invalid_baudrate(self):
        """無効なボーレートで初期化失敗"""
        with pytest.raises(ValueError):
            ArduinoController(port="/dev/ttyUSB0", baudrate=-1)

    def test_arduino_init_invalid_timeout(self):
        """無効なタイムアウトで初期化失敗"""
        with pytest.raises(ValueError):
            ArduinoController(port="/dev/ttyUSB0", timeout=0)


class TestArduinoConnection:
    """Arduino シリアル接続テスト"""

    @patch("src.devices.arduino.serial.Serial")
    def test_arduino_connect_success(self, mock_serial):
        """接続成功"""
        mock_serial.return_value = MagicMock()
        arduino = ArduinoController(port="/dev/ttyUSB0")

        result = arduino.connect()

        assert result is True
        assert arduino.is_connected is True
        mock_serial.assert_called_once()

    @patch("src.devices.arduino.serial.Serial")
    def test_arduino_connect_failure(self, mock_serial):
        """接続失敗"""
        import serial

        mock_serial.side_effect = serial.SerialException("Port not found")
        arduino = ArduinoController(port="/dev/ttyUSB0")

        with pytest.raises(RuntimeError):
            arduino.connect()

        assert arduino.is_connected is False

    @patch("src.devices.arduino.serial.Serial")
    def test_arduino_disconnect_success(self, mock_serial):
        """切断成功"""
        mock_serial_instance = MagicMock()
        mock_serial.return_value = mock_serial_instance
        arduino = ArduinoController(port="/dev/ttyUSB0")

        arduino.connect()
        result = arduino.disconnect()

        assert result is True
        assert arduino.is_connected is False
        mock_serial_instance.close.assert_called_once()


class TestArduinoCommandSend:
    """Arduino コマンド送信テスト"""

    @patch("src.devices.arduino.serial.Serial")
    def test_send_command_success(self, mock_serial):
        """コマンド送信成功"""
        mock_serial_instance = MagicMock()
        mock_serial.return_value = mock_serial_instance
        arduino = ArduinoController(port="/dev/ttyUSB0")
        arduino.connect()

        result = arduino.send_command("IR_SEND:light_001:POWER_ON")

        assert result is True
        mock_serial_instance.write.assert_called_once()

    @patch("src.devices.arduino.serial.Serial")
    def test_send_command_not_connected(self, mock_serial):
        """ポート未接続でのコマンド送信"""
        arduino = ArduinoController(port="/dev/ttyUSB0")

        with pytest.raises(RuntimeError):
            arduino.send_command("IR_SEND:light_001:POWER_ON")

    def test_send_command_invalid_input(self):
        """無効なコマンド入力"""
        arduino = ArduinoController(port="/dev/ttyUSB0")

        with pytest.raises(ValueError):
            arduino.send_command("")

    @patch("src.devices.arduino.serial.Serial")
    def test_send_command_serial_exception(self, mock_serial):
        """シリアル通信エラー"""
        import serial

        mock_serial_instance = MagicMock()
        mock_serial_instance.write.side_effect = serial.SerialException("Write error")
        mock_serial.return_value = mock_serial_instance
        arduino = ArduinoController(port="/dev/ttyUSB0")
        arduino.connect()

        with pytest.raises(RuntimeError):
            arduino.send_command("IR_SEND:light_001:POWER_ON")

        assert arduino.is_connected is False


class TestArduinoResponseRead:
    """Arduino レスポンス受信テスト"""

    @patch("src.devices.arduino.serial.Serial")
    def test_read_response_success(self, mock_serial):
        """レスポンス受信成功"""
        mock_serial_instance = MagicMock()
        mock_serial_instance.readline.return_value = b"OK\n"
        mock_serial.return_value = mock_serial_instance
        arduino = ArduinoController(port="/dev/ttyUSB0")
        arduino.connect()

        response = arduino.read_response()

        assert response == "OK"

    @patch("src.devices.arduino.serial.Serial")
    def test_read_response_timeout(self, mock_serial):
        """レスポンスタイムアウト"""
        mock_serial_instance = MagicMock()
        mock_serial_instance.readline.return_value = b""
        mock_serial.return_value = mock_serial_instance
        arduino = ArduinoController(port="/dev/ttyUSB0")
        arduino.connect()

        with pytest.raises(TimeoutError):
            arduino.read_response(timeout=0.1)

    @patch("src.devices.arduino.serial.Serial")
    def test_read_response_not_connected(self, mock_serial):
        """ポート未接続でのレスポンス受信"""
        arduino = ArduinoController(port="/dev/ttyUSB0")

        with pytest.raises(RuntimeError):
            arduino.read_response()


class TestArduinoIRSignal:
    """Arduino IR LED 信号送信テスト"""

    @patch("src.devices.arduino.serial.Serial")
    def test_send_ir_signal_success(self, mock_serial):
        """IR 信号送信成功"""
        mock_serial_instance = MagicMock()
        mock_serial_instance.readline.return_value = b"OK\n"
        mock_serial.return_value = mock_serial_instance
        arduino = ArduinoController(port="/dev/ttyUSB0")
        arduino.connect()

        result = arduino.send_ir_signal("light_001", "POWER_ON")

        assert result["success"] is True
        assert result["target_device"] == "light_001"
        assert result["command"] == "POWER_ON"
        assert result["status"] == "success"

    @patch("src.devices.arduino.serial.Serial")
    def test_send_ir_signal_failure(self, mock_serial):
        """IR 信号送信失敗"""
        mock_serial_instance = MagicMock()
        mock_serial_instance.readline.return_value = b"ERROR\n"
        mock_serial.return_value = mock_serial_instance
        arduino = ArduinoController(port="/dev/ttyUSB0")
        arduino.connect()

        result = arduino.send_ir_signal("light_001", "POWER_ON", retry=1)

        assert result["success"] is False
        assert result["status"] == "error"

    def test_send_ir_signal_invalid_params(self):
        """無効な IR 信号パラメータ"""
        arduino = ArduinoController(port="/dev/ttyUSB0")

        with pytest.raises(ValueError):
            arduino.send_ir_signal("", "POWER_ON")

    @patch("src.devices.arduino.serial.Serial")
    def test_send_ir_signal_with_retry(self, mock_serial):
        """リトライ機能テスト"""
        mock_serial_instance = MagicMock()
        # 最初は ERROR、次は OK
        mock_serial_instance.readline.side_effect = [b"ERROR\n", b"OK\n"]
        mock_serial.return_value = mock_serial_instance
        arduino = ArduinoController(port="/dev/ttyUSB0")
        arduino.connect()

        result = arduino.send_ir_signal("light_001", "POWER_ON", retry=2)

        assert result["success"] is True


class TestArduinoPing:
    """Arduino Ping テスト"""

    @patch("src.devices.arduino.serial.Serial")
    def test_ping_success(self, mock_serial):
        """Ping 成功"""
        mock_serial_instance = MagicMock()
        mock_serial_instance.readline.return_value = b"OK\n"
        mock_serial.return_value = mock_serial_instance
        arduino = ArduinoController(port="/dev/ttyUSB0")
        arduino.connect()

        result = arduino.ping()

        assert result is True

    @patch("src.devices.arduino.serial.Serial")
    def test_ping_failure(self, mock_serial):
        """Ping 失敗"""
        mock_serial_instance = MagicMock()
        mock_serial_instance.readline.return_value = b"ERROR\n"
        mock_serial.return_value = mock_serial_instance
        arduino = ArduinoController(port="/dev/ttyUSB0")
        arduino.connect()

        result = arduino.ping()

        assert result is False

    def test_ping_not_connected(self):
        """接続なしで Ping"""
        arduino = ArduinoController(port="/dev/ttyUSB0")

        with pytest.raises(RuntimeError):
            arduino.ping()


class TestArduinoStatus:
    """Arduino ステータステスト"""

    def test_get_status_disconnected(self):
        """切断状態のステータス"""
        arduino = ArduinoController(port="/dev/ttyUSB0", name="Arduino_IR")

        status = arduino.get_status()

        assert status["is_connected"] is False
        assert status["status"] == "disconnected"
        assert status["device_type"] == "Arduino"
        assert status["name"] == "Arduino_IR"

    @patch("src.devices.arduino.serial.Serial")
    def test_get_status_connected(self, mock_serial):
        """接続状態のステータス"""
        mock_serial.return_value = MagicMock()
        arduino = ArduinoController(port="/dev/ttyUSB0")
        arduino.connect()

        status = arduino.get_status()

        assert status["is_connected"] is True
        assert status["status"] == "connected"
        assert status["port"] == "/dev/ttyUSB0"


class TestArduinoContextManager:
    """Arduino Context Manager テスト"""

    @patch("src.devices.arduino.serial.Serial")
    def test_context_manager(self, mock_serial):
        """Context Manager での自動接続・切断"""
        mock_serial_instance = MagicMock()
        mock_serial.return_value = mock_serial_instance

        with ArduinoController(port="/dev/ttyUSB0") as arduino:
            assert arduino.is_connected is True

        assert arduino.is_connected is False
        mock_serial_instance.close.assert_called_once()
