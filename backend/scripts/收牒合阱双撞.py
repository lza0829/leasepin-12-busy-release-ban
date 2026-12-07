"""收牒合阱双撞：真双线程同窗对撞，必须失败闭、态不拧花。

两个线程在同一口开阱上同时发起：
  T1 收牒还址（忙点释放，阱开应拒）
  T2 合阱收址（阱收，活牒置夺）
SQLite BEGIN IMMEDIATE + busy_timeout 把两个写事务串行：
  - 先到者按当时阱态落盘，后到者等锁后按新阱态落盘；
  - 不允许两态拧花（既释又夺/证阱号悬空）。

用法：
  python -I scripts/收牒合阱双撞.py [数据目录]
"""
from __future__ import annotations

import os
import sys
import threading
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))


def main() -> int:
    数据目录 = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/leasepin-双撞")
    os.environ["数据目录"] = str(数据目录)

    from app import seed, service

    seed.初始化库()
    service.址面卸净()
    service.开匣划段("段甲")
    service.塞入发现笺("机甲")
    牒 = service.签发租牒()
    阱 = service.记入争址阱(牒["牒号"])
    assert 阱["ok"]

    果: dict = {}

    def 收牒() -> None:
        果["收牒"] = service.收牒还址(牒["牒号"])

    def 合阱() -> None:
        果["合阱"] = service.合阱收址()

    t1 = threading.Thread(target=收牒)
    t2 = threading.Thread(target=合阱)
    t1.start()
    t2.start()
    t1.join()
    t2.join()

    租行 = [x for x in service.列表("租牒本") if x["牒号"] == 牒["牒号"]][0]
    阱行 = [x for x in service.列表("争址阱") if x["阱号"] == 阱["阱号"]][0]
    证 = service.读忙释证()

    # 写锁把双写串行，两种结局都合法，但阱态牒态不许拧花：
    #  A 合先：阱收、牒夺；释等锁后按收后态判“忙释-无活牒”
    #  B 释先：阱开释红留全证（证含阱号/牒号/证号）；合等锁后阱收、牒夺
    assert 果["合阱"]["ok"] is True and 果["合阱"]["阱号"] == 阱["阱号"], 果
    assert 果["收牒"]["ok"] is False, 果
    assert 果["收牒"]["错码"] in ("忙释-阱开仍释", "忙释-无活牒"), 果
    assert 阱行["态"] == "收" and 租行["态"] == "夺", (阱行, 租行)
    if 果["收牒"]["错码"] == "忙释-阱开仍释":
        assert 果["收牒"]["阱号"] == 阱["阱号"]
        assert 果["收牒"]["牒号"] == 牒["牒号"]
        assert any(z["证号"] == 果["收牒"]["证号"] for z in 证)

    # 不变量：全证的阱号/牒号不许悬空，邻证不串
    assert all(z["阱号"] == 阱["阱号"] and z["牒号"] == 牒["牒号"] for z in 证)
    print({
        "脚本": "收牒合阱双撞",
        "收牒果": 果["收牒"],
        "合阱果": 果["合阱"],
        "牒态": 租行["态"],
        "阱态": 阱行["态"],
        "证数": len(证),
        "结论": "失败闭，态未拧花",
    })
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
