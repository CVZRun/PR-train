from __future__ import annotations

import argparse

import core


def register(subparsers: argparse._SubParsersAction) -> None:
    parser = subparsers.add_parser("list", help="列出任务")
    parser.add_argument(
        "--pending",
        action="store_true",
        help="只显示未完成任务",
    )
    parser.add_argument(
        "--category",
        help="只看某个分类",
    )
    parser.set_defaults(func=cmd_list)


def cmd_list(args: argparse.Namespace) -> int:
    tasks = core.filter_tasks(
        core.load_tasks(),
        done=False if args.pending else None,
        category=args.category,
    )
    if not tasks:
        print("（没有任务）")
        return 0
    for task in tasks:
        print(core.format_task(task))
    return 0
