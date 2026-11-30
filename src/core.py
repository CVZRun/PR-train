from __future__ import annotations

import json
import os
import tempfile
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

__all__ = [
    "DATA_PATH",
    "Task",
    "filter_tasks",
    "format_task",
    "load_tasks",
    "next_id",
    "save_tasks",
]

_PRIORITIES: tuple[str, ...] = ("low", "normal", "high")
_DEFAULT_PRIORITY = "normal"
_DEFAULT_CATEGORY = "default"
_ENV_DATA_PATH = "TODO_CLI_DATA"


def _resolve_data_path() -> Path:
    raw = os.environ.get(_ENV_DATA_PATH, "")
    path = Path(raw).expanduser() if raw else Path("tasks.json")
    if not path.is_absolute():
        path = Path.cwd() / path
    return path.resolve()


DATA_PATH: Path = _resolve_data_path()


def _today() -> str:
    return date.today().isoformat()


@dataclass
class Task:
    id: int
    title: str
    done: bool = False
    priority: str = _DEFAULT_PRIORITY
    category: str = _DEFAULT_CATEGORY
    created_at: str = field(default_factory=_today)

    def __post_init__(self) -> None:
        if not isinstance(self.id, int) or isinstance(self.id, bool):
            raise ValueError(f"任务 id 必须是整数，收到: {self.id!r}")
        if not isinstance(self.title, str) or not self.title.strip():
            raise ValueError(f"任务 #{self.id} 的 title 必须是非空字符串")
        if self.priority not in _PRIORITIES:
            raise ValueError(
                f"任务 #{self.id} 的 priority 无效: {self.priority!r}，"
                f"可选值: {', '.join(_PRIORITIES)}"
            )
        if not isinstance(self.category, str):
            raise ValueError(f"任务 #{self.id} 的 category 必须是字符串")

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "done": self.done,
            "priority": self.priority,
            "category": self.category,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> Task:
        if not isinstance(raw, dict):
            raise ValueError("任务记录必须是 JSON 对象")

        try:
            raw_id = raw["id"]
            title = raw["title"]
        except KeyError as exc:
            raise ValueError(f"任务记录缺少必需字段: {exc.args[0]}") from exc

        if isinstance(raw_id, bool):
            raise ValueError("任务记录的 id 必须是整数，不能是布尔值")
        try:
            task_id = int(raw_id)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"任务记录的 id 不是整数: {raw_id!r}") from exc

        if not isinstance(title, str):
            raise ValueError("任务记录的 title 必须是字符串")

        created_at = raw.get("created_at") or _today()
        if not isinstance(created_at, str):
            raise ValueError("任务记录的 created_at 必须是字符串")

        return cls(
            id=task_id,
            title=title,
            done=bool(raw.get("done", False)),
            priority=raw.get("priority", _DEFAULT_PRIORITY),
            category=raw.get("category", _DEFAULT_CATEGORY),
            created_at=created_at,
        )


def load_tasks() -> list[Task]:
    try:
        text = DATA_PATH.read_text(encoding="utf-8")
    except FileNotFoundError:
        return []
    except OSError as exc:
        raise RuntimeError(f"无法读取数据文件 {DATA_PATH}: {exc}") from exc

    try:
        raw = json.loads(text)
    except json.JSONDecodeError as exc:
        raise RuntimeError(
            f"数据文件 {DATA_PATH} 不是合法的 JSON"
            f"（第 {exc.lineno} 行，第 {exc.colno} 列）: {exc.msg}。"
            "请先修复或备份该文件。"
        ) from exc

    if not isinstance(raw, list):
        raise RuntimeError(
            f"数据文件 {DATA_PATH} 的顶层必须是 JSON 数组，"
            f"实际为 {type(raw).__name__}"
        )

    tasks: list[Task] = []
    for position, item in enumerate(raw, start=1):
        try:
            tasks.append(Task.from_dict(item))
        except (ValueError, TypeError) as exc:
            raise RuntimeError(
                f"数据文件 {DATA_PATH} 的第 {position} 条记录无效: {exc}"
            ) from exc
    return tasks


def save_tasks(tasks: Iterable[Task]) -> None:
    payload = [task.to_dict() for task in tasks]

    try:
        DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise RuntimeError(f"无法创建数据目录 {DATA_PATH.parent}: {exc}") from exc

    temporary: Path | None = None
    try:
        fd, temp_name = tempfile.mkstemp(
            prefix=f".{DATA_PATH.name}.",
            suffix=".tmp",
            dir=str(DATA_PATH.parent),
        )
        temporary = Path(temp_name)
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        os.replace(temporary, DATA_PATH)
        temporary = None
    except OSError as exc:
        raise RuntimeError(f"无法写入数据文件 {DATA_PATH}: {exc}") from exc
    finally:
        if temporary is not None:
            try:
                temporary.unlink()
            except OSError:
                pass


def next_id(tasks: Iterable[Task]) -> int:
    return max((task.id for task in tasks), default=0) + 1


def filter_tasks(
    tasks: Iterable[Task],
    done: bool | None = None,
    category: str | None = None,
    keyword: str | None = None,
) -> list[Task]:
    needle = keyword.casefold() if keyword else None
    matched: list[Task] = []
    for task in tasks:
        if done is not None and task.done != done:
            continue
        if category is not None and task.category != category:
            continue
        if needle is not None:
            in_title = needle in task.title.casefold()
            in_category = needle in task.category.casefold()
            if not in_title and not in_category:
                continue
        matched.append(task)
    return matched


def format_task(task: Task) -> str:
    mark = "x" if task.done else " "
    return f"[{mark}] #{task.id} {task.title} ({task.priority}, {task.category})"
