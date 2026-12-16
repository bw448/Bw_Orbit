# -*- coding: utf-8 -*-
"""One command to sync desktop source material -> site -> summary docs.

Steps:
  1. tools/extract_homework.py   (课程资料/遥感/作业分章 -> src/homework.json)
  2. tools/check_site.py         (validate data and local links)
  3. build.py                    (rebuild all pages)
  4. tools/export_summaries.py   (one .docx per subject)

Run: python tools/sync_content.py
"""
import importlib.util
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))


def run(script):
    print("\n==>", script)
    subprocess.run([sys.executable, os.path.join(ROOT, script)], cwd=ROOT, check=True)


def main():
    from extract_homework import BASE as HW_BASE

    if os.path.isdir(HW_BASE):
        run(os.path.join("tools", "extract_homework.py"))
    else:
        print("\n==> 跳过 tools/extract_homework.py（未检测到本机桌面遥感作业源目录；协作者日常只需运行 build.py + check_site.py）")

    run("build.py")
    run(os.path.join("tools", "check_site.py"))

    if importlib.util.find_spec("docx") is not None:
        run(os.path.join("tools", "export_summaries.py"))
    else:
        print("\n==> 跳过 tools/export_summaries.py（未安装 python-docx；不影响网站构建）")

    print("\nAll synced. 网站已重建并通过校验。")


if __name__ == "__main__":
    main()
