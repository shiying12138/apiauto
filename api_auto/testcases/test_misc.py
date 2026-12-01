"""其他接口：延迟 / 任意状态码 / 回显 / 表单 / 搜索 / 统计 —— 数据驱动。"""
import pytest

from common.case_runner import run_case
from common.yaml_util import load_cases

cases = load_cases("data/misc.yaml")


@pytest.mark.parametrize("case", cases, ids=[c["case_name"] for c in cases])
def test_misc(case):
    run_case(case)
