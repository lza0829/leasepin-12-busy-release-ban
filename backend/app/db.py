from __future__ import annotations

import os
import sqlite3
from pathlib import Path


def data_dir() -> Path:
    return Path(os.environ.get("数据目录", "data-smoke"))


def connect() -> sqlite3.Connection:
    data_dir().mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(data_dir() / "leasepin.db", timeout=10)
    con.row_factory = sqlite3.Row
    # 写者撞写者时等锁而不是立刻抛 database is locked，供双线程同窗对撞串行化
    con.execute("PRAGMA busy_timeout=10000")
    return con


def rows(con: sqlite3.Connection, sql: str, args=()) -> list[dict]:
    return [dict(r) for r in con.execute(sql, args).fetchall()]
