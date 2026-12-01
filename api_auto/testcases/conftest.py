"""会话级夹具：1) 被测服务未启动则自动拉起；2) 初始化全局上下文（唯一 run_id 等）。"""
import os
import socket
import subprocess
import time
import uuid
from urllib.parse import urlparse

import pytest

from common.context import Context
from common.logger import logger
from config import env


def _port_open(host, port, timeout=0.5):
    try:
        with socket.create_connection((host, port), timeout):
            return True
    except OSError:
        return False


@pytest.fixture(scope="session", autouse=True)
def ensure_server():
    """若被测服务未运行，则用配置中的脚本拉起；测试结束后停止自己拉起的进程。"""
    p = urlparse(env.BASE_URL)
    host, port = p.hostname, p.port
    if _port_open(host, port):
        logger.info("被测服务已在运行: %s", env.BASE_URL)
        yield
        return

    script = env.SERVER_SCRIPT
    if not script or not os.path.exists(script):
        pytest.skip(f"被测服务未启动，且找不到启动脚本: {script}")

    logger.info("自动启动被测服务: python3 %s -q", script)
    proc = subprocess.Popen(
        ["python3", script, "-q"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    started = False
    try:
        for _ in range(60):
            if _port_open(host, port):
                started = True
                logger.info("被测服务启动成功: %s", env.BASE_URL)
                break
            time.sleep(0.2)
        if not started:
            pytest.fail("被测服务启动超时")
        yield
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
        logger.info("自动拉起的被测服务已停止")


@pytest.fixture(scope="session", autouse=True)
def init_context():
    """每个测试会话生成唯一 run_id，便于创建不重复的测试数据。"""
    run_id = uuid.uuid4().hex[:8]
    Context.set("run_id", run_id)
    Context.set("new_user", f"auto_{run_id}")
    Context.set("new_user_2", f"auto_{run_id}_b")
    logger.info("会话 run_id=%s", run_id)
    yield
