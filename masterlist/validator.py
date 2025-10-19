# masterlist/validator.py
from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, List
import re, unicodedata

from .models import RecordInput, MasterRecord
from .group_rules import GroupRules

__all__ = [
    "ValidationError", "ERR_REQUIRED", "ERR_GROUP_MISMATCH", "ERR_INVALID",
    "normalize_tags", "Validator",
]

# --- エラー型/コード ---------------------------------------------------------

class ValidationError(Exception):
    def __init__(self, field: str, code: str, message: str):
        super().__init__(message)
        self.field = field         # 例: "title" | "name" | "group" | "tags"
        self.code = code           # 例: "required" | "group_mismatch" | "invalid"

ERR_REQUIRED = "required"
ERR_GROUP_MISMATCH = "group_mismatch"
ERR_INVALID = "invalid"

# --- タグ正規化（NFKC + 前後空白トリム + 内部空白1化 + 大小無視で重複排除） ----

_WS = re.compile(r"\s+", re.UNICODE)
_SPLIT = re.compile(r"[,、，]")   # 半角/全角カンマに対応

def _tag_display(s: str) -> str:
    # 表示・保存用
    s = unicodedata.normalize("NFKC", s)
    s = s.strip().strip("\u3000")        # 前後の半角/全角スペース除去
    return _WS.sub(" ", s)               # 内部の連続空白を1スペースへ

def _tag_key(s: str) -> str:
    # 比較用キー（大小無視）
    return _tag_display(s).casefold()

def normalize_tags(raw: Optional[str]) -> List[str]:
    if not raw:
        return []
    out: List[str] = []
    seen: set[str] = set()
    for part in _SPLIT.split(raw):
        disp = _tag_display(part)
        if not disp:
            continue
        key = _tag_key(disp)
        if key in seen:
            continue
        seen.add(key)
        out.append(disp)
    return out

# --- Validator 本体 ----------------------------------------------------------

@dataclass(slots=True)
class Validator:
    rules: GroupRules

    def validate_input(self, input: RecordInput) -> RecordInput:
        # 必須チェック（前後の半角/全角空白を除去して判定）
        title = (input.title or "").strip().strip("\u3000")
        name  = (input.name  or "").strip().strip("\u3000")
        if not title:
            raise ValidationError("title", ERR_REQUIRED, "タイトルは必須です。")
        if not name:
            raise ValidationError("name", ERR_REQUIRED, "名前は必須です。")

        # #1↔#2 妥当性（Step1: NFKC + すべてのUnicode空白全除去 + casefold）
        if not self.rules.is_valid(input.group1, input.group2):
            raise ValidationError("group", ERR_GROUP_MISMATCH, "情報グループの組合せが不正です。")

        # 表示表記への丸め（正規表記に統一）
        g1g2 = self.rules.canonicalize(input.group1, input.group2)
        g1_disp, g2_disp = g1g2 if g1g2 else (input.group1, input.group2)

        # タグは正規化（表示用へ）し、tags_raw をカンマ連結へ整形
        tags_list = normalize_tags(input.tags_raw or "")

        # URL は形式不問。前後の半角/全角空白だけ落とす
        url = input.url.strip().strip("\u3000") if isinstance(input.url, str) else input.url

        return RecordInput(
            group1=g1_disp,
            group2=g2_disp,
            tags_raw=",".join(tags_list),
            title=title,
            name=name,
            url=url,
        )

    def check_id_unique(self, reg_id: str, records: List[MasterRecord]) -> bool:
        # 完全一致が存在しなければ True
        return all(rec.reg_id != reg_id for rec in records)
