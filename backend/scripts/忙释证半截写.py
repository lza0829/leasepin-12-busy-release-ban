"""忙释证半截写：只落证号与半截态（阱号留空），拉起后应由清扫收口。

用法：
  python -I scripts/忙释证半截写.py [数据目录]
默认数据目录 /tmp/leasepin-半写
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))


def main() -> int:
    数据目录 = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/leasepin-半写")
    os.environ["数据目录"] = str(数据目录)

    from app import seed
    from app.modules.忙点释放拒 import busy_rel_gate

    seed.初始化库()  # 拉起即清扫旧残
    r = busy_rel_gate.留半写()
    print({"脚本": "忙释证半截写", "数据目录": str(数据目录), **r})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
