from __future__ import annotations

import argparse
import importlib
import pkgutil
import sys
from pathlib import Path
from types import ModuleType

__all__ = [
    "discover_feature_modules",
    "build_parser",
    "main",
]

_SOURCE_DIR = Path(__file__).resolve().parent
_EXCLUDED = {"core", "todo", "__init__"}


def discover_feature_modules() -> list[ModuleType]:
    found: list[tuple[str, ModuleType]] = []
    for info in pkgutil.iter_modules([str(_SOURCE_DIR)]):
        name = info.name
        if name in _EXCLUDED or name.startswith("_"):
            continue
        module = importlib.import_module(name)
        register = getattr(module, "register", None)
        if register is None:
            continue
        if not callable(register):
            raise RuntimeError(f"功能模块 {name} 的 register 不是可调用对象")
        found.append((name, module))
    found.sort(key=lambda item: item[0])
    return [module for _, module in found]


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
    for module in discover_feature_modules():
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
