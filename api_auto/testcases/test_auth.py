"""鉴权模块：登录 / 当前用户 / 登出 —— 数据驱动。"""
import pytest

from common.case_runner import run_case
from common.yaml_util import load_cases

cases = load_cases("data/auth.yaml")


@pytest.mark.parametrize("case", cases, ids=[c["case_name"] for c in cases])
def test_auth(case):
    run_case(case)
