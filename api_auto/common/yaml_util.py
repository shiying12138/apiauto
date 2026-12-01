"""YAML 工具：读取测试用例数据文件。"""
import os

import yaml

from common import PROJECT_ROOT


def read_yaml(rel_path):
    """读取 data/ 下的 yaml 文件，返回 list/dict。"""
    full = os.path.join(PROJECT_ROOT, rel_path) if not os.path.isabs(rel_path) else rel_path
    with open(full, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_cases(rel_path):
    """读取用例列表（yaml 顶层必须是 list），保证返回 list。"""
    data = read_yaml(rel_path)
    if data is None:
        return []
    if not isinstance(data, list):
        return [data]
    return data
