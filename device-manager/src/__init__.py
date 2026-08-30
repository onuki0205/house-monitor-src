"""House Monitor Device Manager - メインパッケージ"""

__version__ = "1.0.0"
__author__ = "Shunsuke Onuki"

from src.config import config
from src.api import api_client

__all__ = ["config", "api_client", "__version__", "__author__"]