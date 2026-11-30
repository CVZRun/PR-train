from __future__ import annotations

import argparse
import sys

import core


def register(subparsers: argparse._SubParsersAction) -> None:
    parser = subparsers.add_parser("done", help="标记任务为已完成")
    parser.add_argument("task_id", type=int, metavar="ID", help="任务 ID")
    parser.set_defaults(func=cmd_done)


def cmd_done(args: argparse.Namespace) -> int:
    tasks = core.load_tasks()
    for task in tasks:
        if task.id == args.task_id:
            task.done = True
            core.save_tasks(tasks)
            print(f"已完成 #{task.id} {task.title}")
            return 0
    print(f"错误：找不到 #{args.task_id}", file=sys.stderr)
    return 1
