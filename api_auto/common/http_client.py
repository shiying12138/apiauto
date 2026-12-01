"""HTTP 客户端：封装 requests，支持 ${var} 占位符替换、自动鉴权、日志与 Allure 附件。"""
import json
import re

import requests

try:
    import allure
except ImportError:  # pragma: no cover
    allure = None

from common.context import Context
from common.logger import logger
from config import env

_VAR_PATTERN = re.compile(r"\$\{(\w+)\}")


def _substitute(value):
    """递归替换字符串中的 ${var} 占位符（来源 Context）。"""
    if isinstance(value, str):
        def repl(m):
            key = m.group(1)
            if Context.has(key):
                return str(Context.get(key))
            return m.group(0)  # 未定义则保留原样
        return _VAR_PATTERN.sub(repl, value)
    if isinstance(value, dict):
        return {k: _substitute(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_substitute(v) for v in value]
    return value


class HttpClient:
    def __init__(self, base_url=None, timeout=None):
        self.base_url = (base_url or env.BASE_URL).rstrip("/")
        self.timeout = timeout or env.TIMEOUT
        self.session = requests.Session()

    # ---------- 鉴权 ----------
    def login(self):
        """登录并把 token 存入 Context，返回 token。"""
        if Context.has("auth_token"):
            return Context.get("auth_token")
        resp = self.session.post(
            f"{self.base_url}/api/login",
            json={"username": env.USERNAME, "password": env.PASSWORD},
            timeout=self.timeout,
        )
        token = resp.json().get("data", {}).get("token")
        Context.set("auth_token", token)
        logger.info("自动登录完成，token=%s", token)
        return token

    # ---------- 请求发送 ----------
    def send(self, method, url, params=None, json_body=None, data=None,
             headers=None, auth=False, **kwargs):
        method = method.upper()
        full_url = url if url.startswith("http") else f"{self.base_url}{url}"

        # 占位符替换：覆盖 url / params / headers / json / data 全部入口
        full_url = _substitute(full_url)
        params = _substitute(params)
        headers = _substitute(dict(headers or {}))
        json_body = _substitute(json_body)
        data = _substitute(data)

        # 自动鉴权
        if auth:
            token = Context.get("auth_token") or self.login()
            headers["Authorization"] = f"Bearer {token}"

        # 记录请求
        req_info = self._fmt_request(method, full_url, params, json_body, data, headers)
        logger.info("发送请求:\n%s", req_info)
        if allure:
            allure.attach(req_info, name="Request", attachment_type=allure.attachment_type.TEXT)

        try:
            resp = self.session.request(
                method=method, url=full_url, params=params, json=json_body,
                data=data, headers=headers, timeout=self.timeout,
                verify=env.VERIFY, **kwargs,
            )
        except requests.RequestException as e:
            logger.error("请求异常: %s", e)
            if allure:
                allure.attach(str(e), name="Request Error", attachment_type=allure.attachment_type.TEXT)
            raise

        # 记录响应
        resp_info = self._fmt_response(resp)
        logger.info("收到响应:\n%s", resp_info)
        if allure:
            allure.attach(resp_info, name="Response", attachment_type=allure.attachment_type.TEXT)
        return resp

    # ---------- 便捷方法 ----------
    def get(self, url, **kwargs):
        return self.send("GET", url, **kwargs)

    def post(self, url, **kwargs):
        return self.send("POST", url, **kwargs)

    def put(self, url, **kwargs):
        return self.send("PUT", url, **kwargs)

    def delete(self, url, **kwargs):
        return self.send("DELETE", url, **kwargs)

    # ---------- 格式化 ----------
    @staticmethod
    def _fmt_request(method, url, params, json_body, data, headers):
        lines = [f"{method} {url}"]
        if params:
            lines.append(f"params : {json.dumps(params, ensure_ascii=False)}")
        if headers:
            lines.append(f"headers: {json.dumps(headers, ensure_ascii=False)}")
        if json_body is not None:
            lines.append(f"json   : {json.dumps(json_body, ensure_ascii=False)}")
        if data is not None:
            lines.append(f"data   : {data}")
        return "\n".join(lines)

    @staticmethod
    def _fmt_response(resp):
        ct = resp.headers.get("Content-Type", "")
        body_preview = resp.text
        if "json" in ct and body_preview:
            try:
                body_preview = json.dumps(resp.json(), ensure_ascii=False, indent=2)
            except ValueError:
                pass
        return (
            f"status : {resp.status_code}\n"
            f"time   : {resp.elapsed.total_seconds() * 1000:.1f} ms\n"
            f"body   :\n{body_preview[:2000]}"
        )


# 单例，供用例直接使用
client = HttpClient()
