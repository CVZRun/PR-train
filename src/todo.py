from __future__ import annotations

import argparse
import sys
from types import ModuleType

import stats
import search
import export

__all__ = ["FEATURE_MODULES", "build_parser", "main"]

FEATURE_MODULES: tuple[ModuleType, ...] = (stats, search, export)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="todo",
        description="命令行待办清单工具",
    )
    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
        metavar="<功能>",
    )
    for module in FEATURE_MODULES:
        module.register(subparsers)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (RuntimeError, NotImplementedError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
