"""真双线程收牒与合阱同窗对撞：必须失败闭、阱态牒态不拧花。

写锁把两个写事务串行，两种结局都合法：
  A 合先：阱收、牒夺；收牒等锁后报“忙释-无活牒”
  B 释先：阱开释红留全证；合阱等锁后阱收、牒夺
两种序下都不允许出现“释”态与“夺”态拧花，也不允许证的阱号/牒号悬空。
"""
from __future__ import annotations

import threading


def test_收牒合阱双撞(busy_rel_ok):
    client, 牒, 阱 = busy_rel_ok
    果: dict = {}

    def 收牒() -> None:
        果["收牒"] = client.post("/api/收牒还址", json={"牒号": 牒["牒号"]}).json()

    def 合阱() -> None:
        果["合阱"] = client.post("/api/合阱收址").json()

    t1 = threading.Thread(target=收牒)
    t2 = threading.Thread(target=合阱)
    t1.start()
    t2.start()
    t1.join()
    t2.join()

    租行 = [x for x in client.get("/api/列表/租牒本").json() if x["牒号"] == 牒["牒号"]][0]
    阱行 = [x for x in client.get("/api/列表/争址阱").json() if x["阱号"] == 阱["阱号"]][0]
    证 = client.get("/api/读忙释证").json()

    # 合阱只此一家、命中本阱
    assert 果["合阱"]["ok"] is True and 果["合阱"]["阱号"] == 阱["阱号"]
    # 收牒绝不允许成功假释
    assert 果["收牒"]["ok"] is False
    assert 果["收牒"]["错码"] in ("忙释-阱开仍释", "忙释-无活牒")
    # 态不拧花：阱收、牒夺
    assert 阱行["态"] == "收" and 租行["态"] == "夺"
    # 若留了拒证，证号三要素齐全且钉本阱本牒，不悬空不串
    if 果["收牒"]["错码"] == "忙释-阱开仍释":
        assert 果["收牒"]["阱号"] == 阱["阱号"]
        assert 果["收牒"]["牒号"] == 牒["牒号"]
        assert any(z["证号"] == 果["收牒"]["证号"] for z in 证)
    assert all(z["阱号"] == 阱["阱号"] and z["牒号"] == 牒["牒号"] for z in 证)
