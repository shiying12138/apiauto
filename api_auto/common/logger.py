"""日志工具：控制台 + 文件双通道。"""
import logging
import os
from datetime import datetime

from common import PROJECT_ROOT

_LOG_DIR = os.path.join(PROJECT_ROOT, "logs")
os.makedirs(_LOG_DIR, exist_ok=True)
_LOG_FILE = os.path.join(_LOG_DIR, f"test_{datetime.now().strftime('%Y%m%d')}.log")

_logger = logging.getLogger("api_auto")
if not _logger.handlers:
    _logger.setLevel(logging.INFO)
    fmt = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    )
    fh = logging.FileHandler(_LOG_FILE, encoding="utf-8")
    fh.setFormatter(fmt)
    sh = logging.StreamHandler()
    sh.setFormatter(fmt)
    _logger.addHandler(fh)
    _logger.addHandler(sh)

logger = _logger
