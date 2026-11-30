from __future__ import annotations

import argparse
import unicodedata
from typing import Any

import core

__all__ = ["register", "summarize", "cmd_stats"]

_PRIORITY_ORDER = ("high", "normal", "low")


def _display_width(text: str) -> int:
    return sum(
        2 if unicodedata.east_asian_width(char) in ("W", "F") else 1
        for char in text
    )


def _pad(text: str, width: int) -> str:
    return text + " " * max(0, width - _display_width(text))


def summarize(tasks: list[core.Task]) -> dict[str, Any]:
    by_priority = {priority: 0 for priority in _PRIORITY_ORDER}
    by_category: dict[str, int] = {}
    done_count = 0

    for task in tasks:
        if task.done:
            done_count += 1
        by_priority[task.priority] = by_priority.get(task.priority, 0) + 1
        by_category[task.category] = by_category.get(task.category, 0) + 1

    total = len(tasks)
    return {
        "total": total,
        "done": done_count,
        "pending": total - done_count,
        "by_priority": by_priority,
        "by_category": by_category,
    }


def register(subparsers: argparse._SubParsersAction) -> None:
    parser = subparsers.add_parser("stats", help="统计汇总")
    parser.set_defaults(func=cmd_stats)


def cmd_stats(args: argparse.Namespace) -> int:
    tasks = core.load_tasks()
    summary = summarize(tasks)
    priority_width = max(len(priority) for priority in _PRIORITY_ORDER) + 2

    lines = [
        f"总数: {summary['total']}",
        f"未完成: {summary['pending']}",
        f"已完成: {summary['done']}",
        "",
        "按优先级:",
    ]
    for priority in _PRIORITY_ORDER:
        count = summary["by_priority"][priority]
        lines.append(f"  {_pad(priority, priority_width)}{count}")

    lines.extend(["", "按分类:"])
    by_category = summary["by_category"]
    if by_category:
        category_width = max(_display_width(name) for name in by_category) + 2
        ordered = sorted(by_category.items(), key=lambda item: (-item[1], item[0]))
        for category, count in ordered:
            lines.append(f"  {_pad(category, category_width)}{count}")

    print("\n".join(lines))
    return 0
