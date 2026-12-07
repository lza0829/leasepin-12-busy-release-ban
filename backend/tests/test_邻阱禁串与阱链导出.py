"""邻阱票禁串 + 阱链导出后复测：两口阱的忙释证互不串。"""
from __future__ import annotations

from conftest import 铺一牒


def test_邻阱禁串与阱链导出(busy_rel_ok):
    client, 牒甲, 阱甲 = busy_rel_ok

    # 第二口阱：另一指纹、另一活牒、另一地址
    牒乙 = 铺一牒(client, "机丁")
    阱乙 = client.post("/api/记入争址阱", json={"牒号": 牒乙["牒号"]}).json()
    assert 阱乙["ok"] and 阱乙["阱号"] != 阱甲["阱号"]

    r甲 = client.post("/api/收牒还址", json={"牒号": 牒甲["牒号"]}).json()
    r乙 = client.post("/api/收牒还址", json={"牒号": 牒乙["牒号"]}).json()
    assert r甲["ok"] is False and r乙["ok"] is False

    # 按阱号读证，互不串
    证甲 = client.get(f"/api/读忙释证?阱号={阱甲['阱号']}").json()
    证乙 = client.get(f"/api/读忙释证?阱号={阱乙['阱号']}").json()
    assert [z["证号"] for z in 证甲] == [r甲["证号"]]
    assert [z["证号"] for z in 证乙] == [r乙["证号"]]
    assert all(z["牒号"] == 牒甲["牒号"] for z in 证甲)
    assert all(z["牒号"] == 牒乙["牒号"] for z in 证乙)

    # 导出阱链：每阱各自归集本阱证
    链 = client.get("/api/导出阱链").json()
    阱映射 = {w["阱号"]: w for w in 链}
    assert [z["证号"] for z in 阱映射[阱甲["阱号"]]["忙释证"]] == [r甲["证号"]]
    assert [z["证号"] for z in 阱映射[阱乙["阱号"]]["忙释证"]] == [r乙["证号"]]

    # 导出后复测：再拒一次，证仍归本阱，邻阱不串
    r甲2 = client.post("/api/收牒还址", json={"牒号": 牒甲["牒号"]}).json()
    assert r甲2["ok"] is False
    证甲再 = client.get(f"/api/读忙释证?阱号={阱甲['阱号']}").json()
    assert r甲2["证号"] in [z["证号"] for z in 证甲再]
    证乙再 = client.get(f"/api/读忙释证?阱号={阱乙['阱号']}").json()
    assert r甲2["证号"] not in [z["证号"] for z in 证乙再]
