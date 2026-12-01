"""环境配置读取：根据 config.yaml 的 default_env 选择环境参数。"""
import os
import yaml

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_CONFIG_PATH = os.path.join(_PROJECT_ROOT, "config", "config.yaml")


def _load():
    with open(_CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


_CFG = _load()
_ENV_NAME = _CFG.get("default_env", "dev")
ENV = _CFG[_ENV_NAME]

# 便捷访问
BASE_URL = ENV.get("base_url", "")
TIMEOUT = ENV.get("timeout", 10)
VERIFY = ENV.get("verify", False)
USERNAME = ENV.get("username", "admin")
PASSWORD = ENV.get("password", "123456")
SERVER_SCRIPT = ENV.get("server_script", "")

# 注入到共享上下文，供 ${username} / ${password} 占位符替换
from common.context import Context  # noqa: E402
Context.set("username", USERNAME)
Context.set("password", PASSWORD)
Context.set("base_url", BASE_URL)
