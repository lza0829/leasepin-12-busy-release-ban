"""合阱后可释绿：合阱收址后，新活牒走收牒还址必须绿。

联调链：阱开释红 → 合阱收址 → 新牒可释；旧牒被夺、新牒被释，态不拧花。
"""
from __future__ import annotations

from conftest import 铺一牒


def test_合阱后可释绿(busy_rel_ok):
    client, 牒甲, 阱 = busy_rel_ok

    # 先红
    红 = client.post("/api/收牒还址", json={"牒号": 牒甲["牒号"]}).json()
    assert 红["ok"] is False and 红["错码"] == "忙释-阱开仍释"

    # 合阱收址：旧活牒置“夺”，阱置“收”
    合 = client.post("/api/合阱收址").json()
    assert 合["ok"] and 合["阱号"] == 阱["阱号"]
    旧 = [x for x in client.get("/api/列表/租牒本").json() if x["牒号"] == 牒甲["牒号"]][0]
    assert 旧["态"] == "夺"

    # 再发一牒（新址），合阱后正例须绿
    牒乙 = 铺一牒(client, "机丙")
    绿 = client.post("/api/收牒还址", json={"牒号": 牒乙["牒号"]}).json()
    assert 绿["ok"] is True
    assert 绿["牒号"] == 牒乙["牒号"]

    新行 = [x for x in client.get("/api/列表/租牒本").json() if x["牒号"] == 牒乙["牒号"]][0]
    assert 新行["态"] == "释"
    # 旧证仍挂在已收的阱上，不串到新牒
    证 = client.get("/api/读忙释证").json()
    assert all(z["牒号"] != 牒乙["牒号"] for z in 证)

    # 轨：先忙释拒，后释成
    轨 = client.get("/api/列表/续命轨").json()
    assert any(t["牒号"] == 牒甲["牒号"] and t["结果文"] == "忙释拒" for t in 轨)
    assert any(t["牒号"] == 牒乙["牒号"] and t["结果文"] == "释成" for t in 轨)
