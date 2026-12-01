#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""一键执行入口：跑 pytest -> 生成 Allure HTML 报告 -> 提示查看。

用法：
    python3 run.py                # 全量执行 + 生成报告
    python3 run.py -k health      # 透传 pytest 参数（如按关键字过滤）
    python3 run.py --open         # 生成后自动用浏览器打开报告
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))


def main():
    os.chdir(ROOT)

    extra = [a for a in sys.argv[1:] if a != "--open"]
    open_report = "--open" in sys.argv

    pytest_cmd = [
        sys.executable, "-m", "pytest",
        "-v",
        "--alluredir=allure-results",
        "--clean-alluredir",
    ] + extra
    print(">>>", " ".join(pytest_cmd))
    rc = subprocess.call(pytest_cmd)

    # 生成 Allure HTML 报告（无论用例是否全部通过都生成，便于看失败详情）
    report_cmd = ["allure", "generate", "allure-results", "-o", "reports/html", "--clean"]
    print(">>>", " ".join(report_cmd))
    subprocess.call(report_cmd)

    report_index = os.path.join(ROOT, "reports", "html", "index.html")
    print("\n" + "=" * 60)
    if os.path.exists(report_index):
        print(f"Allure 报告已生成: {report_index}")
    else:
        print("报告生成失败，请确认 allure CLI 已安装（参考 README 环境准备）。")
    print("查看报告: allure open reports/html")
    print("=" * 60)

    if open_report and os.path.exists(report_index):
        subprocess.Popen(["allure", "open", "reports/html"])

    sys.exit(rc)


if __name__ == "__main__":
    main()
