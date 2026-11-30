from __future__ import annotations

import argparse

import core

__all__ = ["register", "cmd_search"]


def register(subparsers: argparse._SubParsersAction) -> None:
    parser = subparsers.add_parser("search", help="按关键字搜索任务")
    parser.add_argument("keyword", help="关键字（匹配标题和分类）")
    parser.add_argument("--category", help="再按分类过滤")
    parser.set_defaults(func=cmd_search)


def cmd_search(args: argparse.Namespace) -> int:
    tasks = core.load_tasks()
    matched = core.filter_tasks(
        tasks,
        category=args.category,
        keyword=args.keyword,
    )
    if not matched:
        print("（没有匹配的任务）")
        return 0
    for task in matched:
        print(core.format_task(task))
    return 0
