from __future__ import annotations

import argparse
import importlib
import sys
from types import ModuleType

__all__ = [
    "FEATURE_MODULES",
    "load_feature_modules",
    "build_parser",
    "main",
]

FEATURE_MODULES: tuple[str, ...] = ("add", "delete", "done", "list")


def load_feature_modules() -> list[ModuleType]:
    modules: list[ModuleType] = []
    for name in FEATURE_MODULES:
        try:
            module = importlib.import_module(name)
        except ModuleNotFoundError as exc:
            if exc.name == name:
                continue
            raise
        register = getattr(module, "register", None)
        if not callable(register):
            raise RuntimeError(f"功能模块 {name} 缺少 register(subparsers) 函数")
        modules.append(module)
    return modules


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
    for module in load_feature_modules():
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
