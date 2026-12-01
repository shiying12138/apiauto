"""健康检查 / 接口索引 —— 数据驱动。"""
import pytest

from common.case_runner import run_case
from common.yaml_util import load_cases

cases = load_cases("data/health.yaml")


@pytest.mark.smoke
@pytest.mark.parametrize("case", cases, ids=[c["case_name"] for c in cases])
def test_health(case):
    run_case(case)
