"""根目录 conftest：保证项目根在 sys.path 中，使 `import common / config` 在任意启动方式下可用。"""
import os
import sys

_ROOT = os.path.dirname(os.path.abspath(__file__))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
