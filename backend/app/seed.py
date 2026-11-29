from datetime import datetime, timezone

from app.db import 连接
from app.modules import 进程信号收尸, 组信号广播

STUBS = [
    "信号掩码继承",
    "停止态续投",
    "等待半截收割",
    "僵尸挂账",
    "孤儿过继撕裂",
    "会话领袖信号",
    "管道关闭投递",
    "闹钟定时投递",
    "核心转储闸",
    "优先级抢投",
    "双亲争收",
    "进程组杀令",
    "忽略信号审计",
    "双分叉落账",
    "僵尸容量闸",
    "过继到哨兵",
    "信号队列溢出",
]

建表 = """
CREATE TABLE IF NOT EXISTS 进程树 (
  进程号 TEXT PRIMARY KEY,
  父进程号 TEXT NOT NULL DEFAULT '',
  名 TEXT NOT NULL,
  态 TEXT NOT NULL DEFAULT '运行',
  信号掩码 TEXT NOT NULL DEFAULT '',
  入树时 TEXT NOT NULL,
  更新时 TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS 信号廊 (
  令号 TEXT PRIMARY KEY,
  目标进程号 TEXT NOT NULL,
  信号名 TEXT NOT NULL,
  状态 TEXT NOT NULL DEFAULT '在途',
  投递时 TEXT NOT NULL,
  说明 TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS 退出账 (
  账号 TEXT PRIMARY KEY,
  进程号 TEXT NOT NULL,
  退出码 INTEGER NOT NULL,
  退出时 TEXT NOT NULL,
  说明 TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS 收尸账 (
  收号 TEXT PRIMARY KEY,
  僵尸进程号 TEXT NOT NULL,
  收割方 TEXT NOT NULL,
  收割时 TEXT NOT NULL,
  说明 TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS 空桩 (
  名 TEXT PRIMARY KEY,
  状态 TEXT NOT NULL DEFAULT '空桩'
);
"""

# 旧库补列：CREATE TABLE IF NOT EXISTS 不会给既有表加列，逐条 ALTER 幂等补齐
补列 = {
    "进程树": [("组号", "TEXT NOT NULL DEFAULT ''")],
}


def 现在() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _补列(c) -> None:
    for 表, 列们 in 补列.items():
        现有 = {r["name"] for r in c.execute(f"PRAGMA table_info({表})").fetchall()}
        for 列, 定义 in 列们:
            if 列 not in 现有:
                c.execute(f"ALTER TABLE {表} ADD COLUMN {列} {定义}")


def 初始化库() -> None:
    c = 连接()
    c.executescript(建表)
    _补列(c)
    进程信号收尸.初始化(c)
    组信号广播.初始化(c)
    组信号广播.恢复(c)
    c.execute("DELETE FROM 空桩 WHERE 名=?", (组信号广播.名,))
    for 名 in STUBS:
        c.execute("INSERT OR IGNORE INTO 空桩(名,状态) VALUES(?, '空桩')", (名,))
    c.commit()
    c.close()
