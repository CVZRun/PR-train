from __future__ import annotations

import argparse

import core


def _task_title(value: str) -> str:
    if not value.strip():
        raise argparse.ArgumentTypeError("任务内容不能为空")
    return value


def register(subparsers: argparse._SubParsersAction) -> None:
    parser = subparsers.add_parser("add", help="新建任务")
    parser.add_argument("title", type=_task_title, help="任务内容")
    parser.add_argument(
        "--priority",
        choices=("low", "normal", "high"),
        default="normal",
        help="优先级（默认 normal）",
    )
    parser.add_argument(
        "--category",
        default="default",
        help="分类标签（默认 default）",
    )
    parser.set_defaults(func=cmd_add)


def cmd_add(args: argparse.Namespace) -> int:
    tasks = core.load_tasks()
    task = core.Task(
        id=core.next_id(tasks),
        title=args.title,
        priority=args.priority,
        category=args.category,
    )
    tasks.append(task)
    core.save_tasks(tasks)
    print(f"已添加 #{task.id} {task.title} [{task.priority}]")
    return 0
