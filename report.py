from pathlib import Path
from xml.etree import ElementTree as ET
from collections import Counter
from html import escape
import argparse

ENVIRONMENTS = {
    "unspecified": "环境未标注",
    "sqlite": "SQLite",
    "mysql": "MySQL",
    "chrome-sqlite": "Chrome · SQLite",
    "chrome-mysql": "Chrome · MySQL",
    "edge-sqlite": "Edge · SQLite",
    "edge-mysql": "Edge · MySQL",
}


def render(source, environment):
    labels = dict(
        line.split(" ", 1)
        for line in Path("checks.txt").read_text(encoding="utf8").splitlines()
        if line
    )
    totals = Counter()
    passed = Counter()
    for case in ET.parse(source).iter("testcase"):
        key = case.get("name").partition("[")[0].removeprefix("test_")
        if key not in labels:
            raise ValueError(key)
        totals[key] += 1
        if all(case.find(t) is None for t in ("failure", "error", "skipped")):
            passed[key] += 1
    if not totals:
        raise ValueError("No test cases collected")
    title = "会议室预约"
    rows = "".join(
        f"<tr><td>{escape(labels[k])}</td><td>{passed[k]} / {n}</td></tr>"
        for k, n in totals.items()
    )
    body = f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>{title} · 回归测试</title>
    <style>body{{font:16px/1.6 system-ui;color:#14364a;background:#f1f6fa;width:min(92%,820px);margin:4em auto}}
    header{{background:#10384a;color:white;padding:24px;border-radius:16px}}b{{font-size:34px;color:#84e4cc}}
    table{{background:white;width:100%;margin:20px auto;border-collapse:collapse}}
    th,td{{text-align:left;padding:15px;border-bottom:1px solid #dbe6eb}}td:last-child{{white-space:nowrap;color:#11665d}}</style>
    <header>QA　/　{title}<h1>回归测试报告</h1><b>{sum(passed.values())} / {sum(totals.values())}</b>　用例通过</header>
    <p>回归快照 · {ENVIRONMENTS[environment]}</p>
    <table><tr><th>验证内容</th><th>通过 / 总数</th></tr>{rows}</table></html>"""
    Path("docs").mkdir(exist_ok=True)
    Path("docs/index.html").write_text(body, encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Summarize JUnit checks without logs or parameters"
    )
    parser.add_argument("source")
    parser.add_argument("--environment", choices=ENVIRONMENTS, default="unspecified")
    args = parser.parse_args()
    render(args.source, args.environment)
