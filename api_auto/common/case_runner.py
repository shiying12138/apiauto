"""YAML 用例执行器：发送请求 -> 提取变量 -> 断言响应。"""
import json

try:
    import allure
except ImportError:  # pragma: no cover
    allure = None

from common.assert_util import AssertUtil
from common.context import Context
from common.extract_util import extract
from common.http_client import client, _substitute
from common.logger import logger


def run_case(case):
    """执行单条 YAML 用例，返回响应对象。"""
    # 先对整条用例做占位符替换（使 expect 里的 ${var} 也能解析）
    case = _substitute(case)
    case_name = case.get("case_name", "unnamed")
    if allure:
        allure.dynamic.title(case_name)
        if case.get("description"):
            allure.dynamic.description(case["description"])

    method = case.get("method", "GET")
    url = case.get("url", "")
    params = case.get("params")
    json_body = case.get("json")
    data = case.get("data")
    headers = case.get("headers")
    auth = case.get("auth", False)

    logger.info("========== 执行用例: %s ==========", case_name)
    resp = client.send(
        method=method, url=url, params=params, json_body=json_body,
        data=data, headers=headers, auth=auth,
    )

    # 变量提取（接口关联）
    extract_map = case.get("extract")
    if extract_map:
        try:
            body = resp.json()
        except ValueError:
            body = {}
        got = extract(body, extract_map)
        Context.update(got)
        logger.info("提取变量: %s", json.dumps(got, ensure_ascii=False, default=str))
        if allure:
            allure.attach(
                json.dumps(got, ensure_ascii=False, indent=2, default=str),
                name="Extracted",
                attachment_type=allure.attachment_type.JSON,
            )

    # 断言
    expect = case.get("expect")
    if expect:
        AssertUtil.assert_response(resp, expect)

    return resp
