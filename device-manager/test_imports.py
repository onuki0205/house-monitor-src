"""パッケージインポートテスト"""

import sys
from pathlib import Path

# プロジェクトルートを Python パスに追加
sys.path.insert(0, str(Path(__file__).parent))

# インポートテスト
try:
    from src.config import config
    print(f"✓ config imported: {config}")

    from src.api import api_client
    print(f"✓ api_client imported: {api_client.base_url}")

    # PySerial インポート
    import serial
    print(f"✓ pyserial imported")

    # pytest インポート
    import pytest
    print(f"✓ pytest imported")

    # pylint インポート
    import pylint
    print(f"✓ pylint imported")

    print("\n✅ All imports successful!")

except ImportError as e:
    print(f"❌ Import failed: {e}")
    sys.exit(1)