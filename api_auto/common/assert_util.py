"""断言工具：统一断言 HTTP 响应。"""
import json

from common.extract_util import extract_by_path
from common.logger import logger


def _get_json(resp):
    try:
        return resp.json()
    except (ValueError, json.JSONDecodeError):
        return None


class AssertUtil:
    @staticmethod
    def assert_response(resp, expect):
        """
        expect 支持字段：
          status_code   HTTP 状态码
          code          业务码（响应体 code）
          message       业务消息（精确等于）
          message_contains  业务消息包含
          data          响应体 data 需包含的键值对子集
          path_equals   {路径: 期望值}  如 {"data.status": "UP"}
          path_exists   [路径列表]
          path_contains {路径: 被包含的子串}（适用于字符串值）
        """
        if expect is None:
            return
        body = _get_json(resp)

        if "status_code" in expect:
            actual = resp.status_code
            assert actual == expect["status_code"], (
                f"HTTP 状态码断言失败：期望 {expect['status_code']}，实际 {actual}"
            )

        if "code" in expect:
            assert body is not None, f"响应体非合法 JSON，无法断言 code：{resp.text[:200]}"
            actual = body.get("code")
            assert actual == expect["code"], (
                f"业务码断言失败：期望 {expect['code']}，实际 {actual}，响应体={json.dumps(body, ensure_ascii=False)}"
            )

        if "message" in expect:
            assert body is not None, "响应体非合法 JSON，无法断言 message"
            actual = body.get("message")
            assert actual == expect["message"], (
                f"消息断言失败：期望 {expect['message']!r}，实际 {actual!r}"
            )

        if "message_contains" in expect:
            assert body is not None, "响应体非合法 JSON"
            actual = body.get("message", "")
            assert expect["message_contains"] in actual, (
                f"消息包含断言失败：期望包含 {expect['message_contains']!r}，实际 {actual!r}"
            )

        if "data" in expect:
            assert body is not None, "响应体非合法 JSON，无法断言 data"
            actual_data = body.get("data")
            for k, v in expect["data"].items():
                assert k in (actual_data or {}), (
                    f"data 缺少字段 {k!r}，实际 data={json.dumps(actual_data, ensure_ascii=False)}"
                )
                assert actual_data[k] == v, (
                    f"data 字段 {k!r} 断言失败：期望 {v!r}，实际 {actual_data[k]!r}"
                )

        for path, exp in (expect.get("path_equals") or {}).items():
            actual = extract_by_path(body, path)
            assert actual == exp, (
                f"路径 {path!r} 断言失败：期望 {exp!r}，实际 {actual!r}"
            )

        for path in (expect.get("path_exists") or []):
            actual = extract_by_path(body, path)
            assert actual is not None, f"路径 {path!r} 不存在或为 None"

        for path, sub in (expect.get("path_contains") or {}).items():
            actual = extract_by_path(body, path)
            assert actual is not None and sub in str(actual), (
                f"路径 {path!r} 包含断言失败：期望包含 {sub!r}，实际 {actual!r}"
            )

        for path, length in (expect.get("path_length") or {}).items():
            actual = extract_by_path(body, path)
            assert actual is not None, f"路径 {path!r} 不存在"
            assert hasattr(actual, "__len__"), f"路径 {path!r} 不可计算长度"
            assert len(actual) == length, (
                f"路径 {path!r} 长度断言失败：期望 {length}，实际 {len(actual)}"
            )

        for path, tname in (expect.get("path_type") or {}).items():
            actual = extract_by_path(body, path)
            assert type(actual).__name__ == tname, (
                f"路径 {path!r} 类型断言失败：期望 {tname}，实际 {type(actual).__name__}"
            )

        for path, cond in (expect.get("path_each_equals") or {}).items():
            actual = extract_by_path(body, path)
            assert isinstance(actual, list), f"路径 {path!r} 不是列表"
            for i, item in enumerate(actual):
                for k, v in cond.items():
                    assert item.get(k) == v, (
                        f"路径 {path!r}[{i}].{k!r} 断言失败：期望 {v!r}，实际 {item.get(k)!r}"
                    )

        for path, cond in (expect.get("path_each_contains") or {}).items():
            actual = extract_by_path(body, path)
            assert isinstance(actual, list), f"路径 {path!r} 不是列表"
            for i, item in enumerate(actual):
                for k, sub in cond.items():
                    assert sub in str(item.get(k, "")), (
                        f"路径 {path!r}[{i}].{k!r} 包含断言失败：期望包含 {sub!r}"
                    )

        logger.info("断言通过")
