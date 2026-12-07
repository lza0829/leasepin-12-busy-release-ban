"""共享夹具：busy_rel_ok（阱开且牒活）、busy_rel_torn（忙释证半截残）。

每个测试用独立数据目录，互不串库；卸净保证从空库起。
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("数据目录", str(tmp_path / "db"))
    from app.main import app

    with TestClient(app) as c:
        c.post("/api/址面卸净")
        yield c


def 铺一牒(c: TestClient, 指纹: str = "机甲") -> dict:
    """开段 → 发现笺 → 活牒，返回含牒号/地址的租牒行。段已开可复用。"""
    段 = c.post("/api/开匣划段", json={"段号": "段甲"}).json()
    assert 段["ok"] or 段.get("错码") == "段已开"
    assert c.post("/api/塞入发现笺", json={"主机指纹": 指纹}).json()["ok"]
    r = c.post("/api/签发租牒").json()
    assert r["ok"]
    return r


@pytest.fixture()
def busy_rel_ok(client):
    """阱开且牒活：活牒地址上挂着一口开阱。"""
    牒 = 铺一牒(client)
    阱 = client.post("/api/记入争址阱", json={"牒号": 牒["牒号"]}).json()
    assert 阱["ok"]
    return client, 牒, 阱


@pytest.fixture()
def busy_rel_torn(client):
    """忙释证半截残：证号已写、阱号留空。"""
    牒 = 铺一牒(client)
    半 = client.post("/api/忙释证半截写", json={"牒号": 牒["牒号"]}).json()
    assert 半["ok"] and 半["态"] == "半截"
    return client, 牒, 半
