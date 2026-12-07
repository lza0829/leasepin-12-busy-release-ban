"""忙点释放拒 · busy_rel_gate

唯一一条线：争址阱开态驱动拒释。
- 释放动作在同一事务里先看阱态：命中开阱即整体失败闭，绝不先改牒态再补票。
- 忙释拒证是门闩的“产物”，不是放行凭据：无证却牒变释即为错。
- 忙释半截残（证号在而阱号/牒号缺）由清扫收口，清扫前禁止假释。
- 邻阱票禁串：证只认本阱号，导出阱链按阱各自归集。
"""
from __future__ import annotations

from app.db import connect, rows

# 错码：忙点仍释。前缀“忙释”钉死。
错码_阱开仍释 = "忙释-阱开仍释"
错码_无活牒 = "忙释-无活牒"

# 续命轨动作/结果文（轨为主写，阱/牒本/主机谱旁听）
动作 = "释"
结果_拒 = "忙释拒"
结果_成 = "释成"


def 建表(con) -> None:
    """忙释拒证表。半截态由清扫收口，不参与任何放行判断。"""
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS 忙释证(
          证号 TEXT PRIMARY KEY,
          阱号 TEXT,
          牒号 TEXT,
          态 TEXT NOT NULL
        )
        """
    )


def _进号(con) -> int:
    n = int(con.execute("SELECT 值 FROM 元 WHERE 键='序号'").fetchone()["值"]) + 1
    con.execute("UPDATE 元 SET 值=? WHERE 键='序号'", (str(n),))
    return n


def _下一证号(con) -> str:
    return f"忙释证-{_进号(con):04d}"


def _下一轨号(con) -> str:
    return f"轨-{_进号(con):04d}"


def 清扫半写() -> dict:
    """拉起收口：清掉忙释半截残（证号在而阱号/牒号缺）。

    残证只删不放行——清扫前后都禁止凭残证假释。
    """
    con = connect()
    残 = rows(
        con,
        "SELECT * FROM 忙释证 WHERE 态='半截' OR 阱号 IS NULL OR 牒号 IS NULL",
    )
    con.execute(
        "DELETE FROM 忙释证 WHERE 态='半截' OR 阱号 IS NULL OR 牒号 IS NULL"
    )
    con.commit()
    con.close()
    return {"ok": True, "清扫数": len(残), "残证号": [r["证号"] for r in 残]}


def 留半写(牒号: str | None = None) -> dict:
    """测试/脚本钩子：只写证号与半截态，阱号留空，模拟忙释证半截写。"""
    con = connect()
    建表(con)
    证号 = _下一证号(con)
    con.execute(
        "INSERT INTO 忙释证(证号,阱号,牒号,态) VALUES(?,?,?,?)",
        (证号, None, 牒号, "半截"),
    )
    con.commit()
    con.close()
    return {"ok": True, "证号": 证号, "态": "半截"}


def _活牒(con, 牒号: str | None):
    if 牒号:
        return con.execute(
            "SELECT * FROM 租牒本 WHERE 牒号=? AND 态='活'", (牒号,)
        ).fetchone()
    return con.execute(
        "SELECT * FROM 租牒本 WHERE 态='活' ORDER BY 牒号 DESC LIMIT 1"
    ).fetchone()


def 忙点释放(牒号: str | None = None) -> dict:
    """争址阱开态下释放必须失败闭；阱收后同流程正例须绿。

    一条线（阱态驱动拒释），一个事务：
      1. BEGIN IMMEDIATE 抢写锁，与合阱收址串行化；
      2. 读阱态——该牒地址上有开阱即拒，写忙释拒证、写轨，整体提交，牒态不动；
      3. 无开阱才允许释，牒态/主机谱/轨同事务落盘。
    任何异常回滚，杜绝阱态与牒态拧花。
    """
    con = connect()
    建表(con)
    try:
        con.execute("BEGIN IMMEDIATE")
        lease = _活牒(con, 牒号)
        if not lease:
            con.execute("ROLLBACK")
            con.close()
            return {"ok": False, "错码": 错码_无活牒}
        # 忙点闩：只钉在“阱开态驱动拒释”这一条线上
        w = con.execute(
            "SELECT * FROM 争址阱 WHERE 地址=? AND 态='开' ORDER BY 阱号 LIMIT 1",
            (lease["地址"],),
        ).fetchone()
        if w:
            证号 = _下一证号(con)
            con.execute(
                "INSERT INTO 忙释证(证号,阱号,牒号,态) VALUES(?,?,?,?)",
                (证号, w["阱号"], lease["牒号"], "全"),
            )
            轨号 = _下一轨号(con)
            con.execute(
                "INSERT INTO 续命轨(轨号,牒号,动作,结果文) VALUES(?,?,?,?)",
                (轨号, lease["牒号"], 动作, 结果_拒),
            )
            con.execute("COMMIT")
            con.close()
            # 拒证含阱号、牒号、证号
            return {
                "ok": False,
                "错码": 错码_阱开仍释,
                "证号": 证号,
                "阱号": w["阱号"],
                "牒号": lease["牒号"],
            }
        # 阱收（或本就无阱）：正例放行，落盘与原收牒还址等价
        con.execute("UPDATE 租牒本 SET 态='释' WHERE 牒号=?", (lease["牒号"],))
        con.execute(
            "UPDATE 主机谱 SET 在线='否' WHERE 主机指纹=?", (lease["主机指纹"],)
        )
        轨号 = _下一轨号(con)
        con.execute(
            "INSERT INTO 续命轨(轨号,牒号,动作,结果文) VALUES(?,?,?,?)",
            (轨号, lease["牒号"], 动作, 结果_成),
        )
        con.execute("COMMIT")
        con.close()
        return {"ok": True, "轨号": 轨号, "牒号": lease["牒号"]}
    except Exception:
        # 失败闭：任何意外整体回滚，不留半态
        con.execute("ROLLBACK")
        con.close()
        raise


def 读忙释证(阱号: str | None = None) -> list[dict]:
    """读忙释证。只返回全证；半截残不算证，禁止假释。"""
    con = connect()
    建表(con)
    if 阱号:
        out = rows(
            con,
            "SELECT * FROM 忙释证 WHERE 态='全' AND 阱号=? ORDER BY 证号",
            (阱号,),
        )
    else:
        out = rows(con, "SELECT * FROM 忙释证 WHERE 态='全' ORDER BY 证号")
    con.close()
    return out


def 导出阱链() -> list[dict]:
    """导出阱链：每个阱各自归集本阱的忙释证，邻阱票禁串。"""
    con = connect()
    建表(con)
    阱列 = rows(con, "SELECT * FROM 争址阱 ORDER BY 阱号")
    for w in 阱列:
        w["忙释证"] = rows(
            con,
            "SELECT 证号,牒号,态 FROM 忙释证 WHERE 阱号=? AND 态='全' ORDER BY 证号",
            (w["阱号"],),
        )
    con.close()
    return 阱列


def 址核位补钉(g: dict) -> dict:
    """址核位列：阱号、忙释证有无、阱态、牒态同屏。"""
    con = connect()
    建表(con)
    开阱 = rows(con, "SELECT * FROM 争址阱 WHERE 态='开' ORDER BY 阱号")
    残数 = con.execute(
        "SELECT COUNT(*) c FROM 忙释证 WHERE 态='半截' OR 阱号 IS NULL OR 牒号 IS NULL"
    ).fetchone()["c"]
    全证 = rows(con, "SELECT * FROM 忙释证 WHERE 态='全' ORDER BY 证号")
    列 = []
    for w in 开阱:
        本阱证 = [z for z in 全证 if z["阱号"] == w["阱号"]]
        牒 = con.execute(
            "SELECT 态 FROM 租牒本 WHERE 地址=? ORDER BY 牒号 DESC LIMIT 1",
            (w["地址"],),
        ).fetchone()
        列.append(
            {
                "阱号": w["阱号"],
                "阱态": w["态"],
                "地址": w["地址"],
                "忙释证": "有" if 本阱证 else "无",
                "证号": [z["证号"] for z in 本阱证],
                "牒态": 牒["态"] if 牒 else "无牒",
            }
        )
    con.close()
    return {
        "阱开列": 列,
        "忙释证数": len(全证),
        "半截残": 残数,
        **g,
    }
