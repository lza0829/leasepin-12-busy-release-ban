"""阱开态释红：争址阱开着，收牒还址必须失败闭。

不变量：
- 错码钉死“忙释-阱开仍释”；
- 忙释拒证含阱号、牒号、证号；
- 牒态仍活、阱态仍开（阱态与牒态不拧花）；
- 续命轨主写一条“忙释拒”，主机谱旁听仍在线。
"""
from __future__ import annotations


def test_阱开态释红(busy_rel_ok):
    client, 牒, 阱 = busy_rel_ok
    r = client.post("/api/收牒还址", json={"牒号": 牒["牒号"]}).json()

    # 失败闭，错码前缀“忙释”且钉死
    assert r["ok"] is False
    assert r["错码"] == "忙释-阱开仍释"

    # 拒证含阱号、牒号、证号
    assert r["证号"]
    assert r["阱号"] == 阱["阱号"]
    assert r["牒号"] == 牒["牒号"]

    证列 = client.get("/api/读忙释证").json()
    assert any(z["证号"] == r["证号"] and z["阱号"] == 阱["阱号"]
               and z["牒号"] == 牒["牒号"] and z["态"] == "全" for z in 证列)

    # 阱态与牒态不拧花
    租行 = [x for x in client.get("/api/列表/租牒本").json() if x["牒号"] == 牒["牒号"]][0]
    assert 租行["态"] == "活"
    阱行 = [x for x in client.get("/api/列表/争址阱").json() if x["阱号"] == 阱["阱号"]][0]
    assert 阱行["态"] == "开"

    # 续命轨主写，结果文为忙释拒
    轨 = client.get("/api/列表/续命轨").json()
    assert any(t["牒号"] == 牒["牒号"] and t["动作"] == "释"
               and t["结果文"] == "忙释拒" for t in 轨)

    # 主机谱旁听：未被点成下线
    谱 = client.get("/api/列表/主机谱").json()
    assert all(h["在线"] == "是" for h in 谱)


def test_无证却牒变释即错(busy_rel_ok):
    """反向钉：拒释路径上若没有全证，就不允许出现任何释态牒。"""
    client, 牒, 阱 = busy_rel_ok
    r = client.post("/api/收牒还址", json={"牒号": 牒["牒号"]}).json()
    assert r["ok"] is False
    证 = client.get("/api/读忙释证").json()
    释牒 = [x for x in client.get("/api/列表/租牒本").json() if x["态"] == "释"]
    # 有拒必有证；无释态牒
    assert len(证) == 1
    assert 释牒 == []
