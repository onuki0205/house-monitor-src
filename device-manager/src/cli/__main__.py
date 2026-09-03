"""
CLI Module Entrypoint

python -m src.cli で実行可能
"""

import sys
from .cli import main

if __name__ == "__main__":
    sys.exit(main())
