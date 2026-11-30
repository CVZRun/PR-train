from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

import core

__all__ = ["register", "to_csv_rows", "export_csv", "cmd_export"]

_CSV_HEADER = ("id", "title", "done", "priority", "category", "created_at")


def to_csv_rows(tasks: list[core.Task]) -> list[list[str]]:
    rows = [list(_CSV_HEADER)]
    for task in tasks:
        rows.append([
            str(task.id),
            task.title,
            "yes" if task.done else "no",
            task.priority,
            task.category,
            task.created_at,
        ])
    return rows


def export_csv(tasks: list[core.Task], path: str | Path) -> int:
    rows = to_csv_rows(tasks)
    with open(path, "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerows(rows)
    return len(tasks)


def register(subparsers: argparse._SubParsersAction) -> None:
    parser = subparsers.add_parser("export", help="导出任务到 CSV")
    parser.add_argument("path", help="输出文件路径")
    parser.set_defaults(func=cmd_export)


def cmd_export(args: argparse.Namespace) -> int:
    tasks = core.load_tasks()
    try:
        count = export_csv(tasks, args.path)
    except OSError as exc:
        print(f"错误：无法写入 {args.path}: {exc}", file=sys.stderr)
        return 1
    print(f"已导出 {count} 条到 {args.path}")
    return 0
