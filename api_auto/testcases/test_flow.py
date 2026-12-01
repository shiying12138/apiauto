"""业务流程测试：跨接口串联、动态参数传递、鉴权生命周期。"""
import uuid

import pytest

from common.context import Context
from common.http_client import client
from config import env


@pytest.mark.smoke
@pytest.mark.flow
def test_auth_flow_login_profile_logout():
    """鉴权全流程：登录拿 token -> 访问 profile -> 登出 -> token 失效。"""
    # 1. 登录
    resp = client.post(
        "/api/login",
        json_body={"username": env.USERNAME, "password": env.PASSWORD},
    )
    assert resp.status_code == 200
    token = resp.json()["data"]["token"]
    assert token, "登录未返回 token"

    # 2. 带 token 访问 profile
    resp = client.get("/api/profile", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["username"] == "admin"
    assert data["role"] == "ADMIN"
    assert "user:read" in data["permissions"]

    # 3. 登出使 token 失效
    resp = client.send("DELETE", "/api/logout", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200

    # 4. 用失效 token 再访问 profile -> 401
    resp = client.get("/api/profile", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 401
    assert resp.json()["code"] == 10001


@pytest.mark.flow
def test_user_create_search_cleanup_flow():
    """数据关联流程：创建用户 -> 用关键词搜索能命中 -> 删除清理。"""
    username = f"flow_{uuid.uuid4().hex[:6]}"

    # 1. 创建
    resp = client.post("/api/users", json_body={"username": username, "department": "测试部"})
    assert resp.status_code == 201
    uid = resp.json()["data"]["id"]

    # 2. 关键词搜索应命中刚创建的用户
    resp = client.get("/api/search", params={"q": username})
    assert resp.status_code == 200
    items = resp.json()["data"]["items"]
    assert any(u["username"] == username for u in items), "搜索未命中新建用户"

    # 3. 列表按部门过滤也应包含该用户
    resp = client.get("/api/users", params={"page": 1, "size": 100, "department": "测试部"})
    items = resp.json()["data"]["items"]
    assert any(u["id"] == uid for u in items), "部门过滤未包含新建用户"

    # 4. 清理
    resp = client.delete(f"/api/users/{uid}")
    assert resp.status_code == 204


@pytest.mark.flow
def test_context_variable_substitution():
    """验证占位符替换链路：提取变量后在后续请求 url / params 中透传。"""
    username = f"sub_{uuid.uuid4().hex[:6]}"
    resp = client.post("/api/users", json_body={"username": username})
    assert resp.status_code == 201
    Context.set("sub_uid", resp.json()["data"]["id"])

    # 用 ${sub_uid} 占位符访问详情（http_client 会从 Context 替换）
    resp = client.get("/api/users/${sub_uid}")
    assert resp.status_code == 200
    assert resp.json()["data"]["username"] == username

    # 清理
    client.delete(f"/api/users/{Context.get('sub_uid')}")
