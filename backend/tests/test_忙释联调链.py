"""联调链：阱开释红 → 阱收可释 → 半写回空 → 无证再释红；忙释号与阱号同屏。"""
from __future__ import annotations

from conftest import 铺一牒


def test_忙释联调链(busy_rel_ok):
    client, 牒甲, 阱甲 = busy_rel_ok

    # 1) 阱开释红
    红1 = client.post("/api/收牒还址", json={"牒号": 牒甲["牒号"]}).json()
    assert 红1["ok"] is False and 红1["错码"] == "忙释-阱开仍释"
    assert 红1["证号"] and 红1["阱号"] == 阱甲["阱号"]

    # 2) 合阱收址，旧牒置夺
    assert client.post("/api/合阱收址").json()["ok"] is True

    # 3) 阱收可释：新牒正例绿
    牒乙 = 铺一牒(client, "机联")
    绿 = client.post("/api/收牒还址", json={"牒号": 牒乙["牒号"]}).json()
    assert 绿["ok"] is True

    # 4) 半写回空
    client.post("/api/忙释证半截写")
    assert client.get("/api/址况览").json()["忙释残"] == 1
    扫 = client.post("/api/忙释残清扫").json()
    assert 扫["ok"] and client.get("/api/址况览").json()["忙释残"] == 0

    # 5) 无证再释红：再开一阱，每次拒都同刻落证
    牒丙 = 铺一牒(client, "机联二")
    阱丙 = client.post("/api/记入争址阱", json={"牒号": 牒丙["牒号"]}).json()
    红2 = client.post("/api/收牒还址", json={"牒号": 牒丙["牒号"]}).json()
    assert 红2["ok"] is False and 红2["错码"] == "忙释-阱开仍释"
    assert 红2["证号"] and 红2["证号"] != 红1["证号"]
    assert 红2["阱号"] == 阱丙["阱号"]
    # 拒后必有证，无释态牒
    assert any(z["证号"] == 红2["证号"] for z in client.get("/api/读忙释证").json())
    assert all(x["态"] != "释" or x["牒号"] == 牒乙["牒号"]
               for x in client.get("/api/列表/租牒本").json())

    # 6) 忙释号与阱号同屏：址核位阱开列、导出阱链都带证号
    核 = client.get("/api/址核位").json()
    列 = [w for w in 核["阱开列"] if w["阱号"] == 阱丙["阱号"]][0]
    assert 红2["证号"] in 列["证号"] and 列["阱号"] == 阱丙["阱号"]
    链 = {w["阱号"]: w for w in client.get("/api/导出阱链").json()}
    assert 红2["证号"] in [z["证号"] for z in 链[阱丙["阱号"]]["忙释证"]]
    # 旧阱的证不串到新阱
    assert 红1["证号"] not in [z["证号"] for z in 链[阱丙["阱号"]]["忙释证"]]
