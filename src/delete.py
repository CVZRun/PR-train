from __future__ import annotations

import argparse
import sys

import core


def register(subparsers: argparse._SubParsersAction) -> None:
    parser = subparsers.add_parser("delete", help="删除任务")
    parser.add_argument("task_id", type=int, metavar="ID", help="任务 ID")
    parser.set_defaults(func=cmd_delete)


def cmd_delete(args: argparse.Namespace) -> int:
    tasks = core.load_tasks()
    for index, task in enumerate(tasks):
        if task.id == args.task_id:
            del tasks[index]
            core.save_tasks(tasks)
            print(f"已删除 #{task.id} {task.title}")
            return 0
    print(f"错误：找不到 #{args.task_id}", file=sys.stderr)
    return 1
