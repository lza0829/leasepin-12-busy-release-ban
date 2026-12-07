"""缺忙释证再释红：每次阱开态拒释都必须同刻落证；无证却牒变释即错。

重复拒释两次 → 两张全证，证号各自不同且都钉本阱；牒始终活。
"""
from __future__ import annotations


def test_缺忙释证再释红(busy_rel_ok):
    client, 牒, 阱 = busy_rel_ok

    第一次 = client.post("/api/收牒还址", json={"牒号": 牒["牒号"]}).json()
    第二次 = client.post("/api/收牒还址", json={"牒号": 牒["牒号"]}).json()

    for r in (第一次, 第二次):
        assert r["ok"] is False and r["错码"] == "忙释-阱开仍释"
        assert r["阱号"] == 阱["阱号"] and r["牒号"] == 牒["牒号"]
        assert r["证号"]

    # 两次拒释两张证，证号不重，都钉在本阱本牒
    assert 第一次["证号"] != 第二次["证号"]
    证 = client.get("/api/读忙释证").json()
    assert len(证) == 2
    assert {z["证号"] for z in 证} == {第一次["证号"], 第二次["证号"]}
    assert all(z["阱号"] == 阱["阱号"] and z["牒号"] == 牒["牒号"] for z in 证)

    # 无释态牒：无证却牒变释即错的反向保证
    assert all(x["态"] != "释" for x in client.get("/api/列表/租牒本").json())

    # 址核位同屏：阱号、忙释证有无、阱态、牒态
    核 = client.get("/api/址核位").json()
    列 = [w for w in 核["阱开列"] if w["阱号"] == 阱["阱号"]][0]
    assert 列["忙释证"] == "有" and 列["阱态"] == "开" and 列["牒态"] == "活"
