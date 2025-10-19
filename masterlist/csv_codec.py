# masterlist/csv_codec.py
from __future__ import annotations
from typing import List
from .models import MasterRecord

COLUMN_ORDER = [
    "No", "情報グループ#1", "情報グループ#2", "タグ",
    "タイトル", "名前", "URL", "日時", "登録ID",
]

def join_tags(tags: List[str]) -> str:
    # ここでは単純 join（Step2 の正規化済み前提）
    return ",".join(tags) if tags else ""

def split_tags(s: str) -> List[str]:
    if not s:
        return []
    parts = s.split(",")
    # 空要素は除去（CSV上のミスや歴史的データ対策）
    return [p for p in parts if p != ""]

def encode(record: MasterRecord) -> List[str]:
    """MasterRecord → CSV行（文字列リスト）。常時クォートは Step5 の writer 設定で実施。"""
    return [
        str(record.no),
        record.group1,
        record.group2,
        join_tags(record.tags),
        record.title,
        record.name,
        record.url or "",
        record.date,
        record.reg_id,
    ]

def decode(row: List[str]) -> MasterRecord:
    """CSV行（文字列リスト）→ MasterRecord。列数/型の最小限チェックのみ。"""
    if len(row) != 9:
        raise ValueError(f"Row length must be 9, got {len(row)}")
    no_str, g1, g2, tags_s, title, name, url_s, date, reg_id = row
    try:
        no = int(no_str)
    except Exception as e:
        raise ValueError(f"No must be int, got {no_str!r}") from e
    url = url_s if url_s != "" else None
    tags = split_tags(tags_s)
    return MasterRecord(
        no=no, group1=g1, group2=g2, tags=tags,
        title=title, name=name, url=url, date=date, reg_id=reg_id
    )
