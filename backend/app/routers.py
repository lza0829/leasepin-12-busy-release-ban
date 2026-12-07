from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app import service

api = APIRouter(prefix="/api")


class 划段体(BaseModel):
    段号: str = Field(default="段甲")


class 发现体(BaseModel):
    主机指纹: str = Field(default="机甲")


class 牒号体(BaseModel):
    牒号: str | None = Field(default=None)


@api.get("/址况览")
def 址况览():
    return service.址况览()


@api.get("/列表/{name}")
def 列表(name: str):
    return service.列表(name)


@api.get("/址核位")
def 址核位():
    return service.址核位()


@api.post("/址面卸净")
def 址面卸净():
    return service.址面卸净()


@api.post("/开匣划段")
def 开匣划段(body: 划段体):
    return service.开匣划段(body.段号)


@api.post("/塞入发现笺")
def 塞入发现笺(body: 发现体):
    return service.塞入发现笺(body.主机指纹)


@api.post("/签发租牒")
def 签发租牒():
    return service.签发租牒()


@api.post("/延牒加代")
def 延牒加代():
    return service.延牒加代()


@api.post("/收牒还址")
def 收牒还址(body: 牒号体 | None = None):
    return service.收牒还址(body.牒号 if body else None)


@api.post("/记入争址阱")
def 记入争址阱(body: 牒号体 | None = None):
    return service.记入争址阱(body.牒号 if body else None)


@api.post("/合阱收址")
def 合阱收址():
    return service.合阱收址()


@api.post("/发址砍半票")
def 发址砍半票():
    return service.发址砍半票()


@api.get("/读忙释证")
def 读忙释证(阱号: str | None = None):
    return service.读忙释证(阱号)


@api.post("/忙释证半截写")
def 忙释证半截写(body: 牒号体 | None = None):
    return service.忙释证半截写(body.牒号 if body else None)


@api.post("/忙释残清扫")
def 忙释残清扫():
    return service.忙释残清扫()


@api.get("/导出阱链")
def 导出阱链():
    return service.导出阱链()
