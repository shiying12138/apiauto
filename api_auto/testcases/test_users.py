"""用户模块：YAML 数据驱动（列表/详情/创建-异常/更新-异常/删除-异常） + Python 全生命周期串联。"""
import uuid

import pytest

from common.case_runner import run_case
from common.http_client import client
from common.yaml_util import load_cases

cases = load_cases("data/users.yaml")


@pytest.mark.parametrize("case", cases, ids=[c["case_name"] for c in cases])
def test_users(case):
    run_case(case)


@pytest.mark.smoke
@pytest.mark.flow
def test_user_lifecycle():
    """用户全生命周期：创建 -> 详情 -> 更新 -> 删除 -> 再查/再删均 404。"""
    username = f"life_{uuid.uuid4().hex[:8]}"

    # 1. 创建
    resp = client.post(
        "/api/users",
        json_body={"username": username, "name": "测试员", "age": 30, "department": "测试部"},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["code"] == 0
    data = body["data"]
    uid = data["id"]
    assert isinstance(uid, int)
    assert data["username"] == username
    assert data["active"] is True  # 默认值

    # 2. 查询详情
    resp = client.get(f"/api/users/{uid}")
    assert resp.status_code == 200
    assert resp.json()["data"]["id"] == uid

    # 3. 更新（局部更新）
    resp = client.put(f"/api/users/{uid}", json_body={"name": "改过的名字", "age": 31})
    assert resp.status_code == 200
    updated = resp.json()["data"]
    assert updated["name"] == "改过的名字"
    assert updated["age"] == 31
    assert updated["username"] == username  # 未传字段保持不变

    # 4. 删除 -> 204 无响应体
    resp = client.delete(f"/api/users/{uid}")
    assert resp.status_code == 204
    assert resp.text == ""

    # 5. 再查 -> 404
    resp = client.get(f"/api/users/{uid}")
    assert resp.status_code == 404
    assert resp.json()["code"] == 40401

    # 6. 再删 -> 404
    resp = client.delete(f"/api/users/{uid}")
    assert resp.status_code == 404
    assert resp.json()["code"] == 40401
