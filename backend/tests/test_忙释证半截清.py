"""忙释证半截清：半截残拉起后禁止假释，清扫回空。

- 半截残不算证，读忙释证看不到；
- 残在时收牒还址仍按阱态/活牒正常判，绝不凭残证假释或假拒；
- 清扫后残证回空；重启进程（startup 钩子）同样自动清扫。
"""
from __future__ import annotations


def test_忙释证半截清(busy_rel_torn, tmp_path, monkeypatch):
    client, 牒, 半 = busy_rel_torn

    # 半截残不算证
    assert client.get("/api/读忙释证").json() == []
    览 = client.get("/api/址况览").json()
    assert 览["忙释残"] == 1 and 览["忙释证"] == 0

    # 残证不影响正常释放：无开阱 → 绿，且不是凭残证放行
    绿 = client.post("/api/收牒还址", json={"牒号": 牒["牒号"]}).json()
    assert 绿["ok"] is True
    行 = [x for x in client.get("/api/列表/租牒本").json() if x["牒号"] == 牒["牒号"]][0]
    assert 行["态"] == "释"

    # 再造一残（夹具那张残仍在），显式清扫回空：两张半截一起收口
    残2 = client.post("/api/忙释证半截写").json()
    assert 残2["态"] == "半截"
    扫 = client.post("/api/忙释残清扫").json()
    assert 扫["ok"] and 扫["清扫数"] == 2
    assert client.get("/api/读忙释证").json() == []
    表 = client.get("/api/列表/忙释证").json()
    assert [z for z in 表 if z["态"] == "半截"] == []

    # 重启进程：startup 钩子自动清扫新留下的半截残
    client.post("/api/忙释证半截写")
    from fastapi.testclient import TestClient

    from app.main import app

    with TestClient(app) as c2:
        assert c2.get("/api/址况览").json()["忙释残"] == 0
