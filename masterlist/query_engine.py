from __future__ import annotations
from typing import List
from dataclasses import dataclass

from .models import MasterRecord, SearchCriteria, SortSpec, PageRequest, Page


# -----------------------------
# 内部ヘルパ
# -----------------------------
def _cf(s: str) -> str:
    return s.casefold()

def _trim_cf_or_none(s: str | None) -> str | None:
    if s is None:
        return None
    return s.strip().strip("\u3000").casefold()

def _match_contains(hay: str, needle: str) -> bool:
    return needle in hay

def _date_in_range(date: str, date_from: str | None, date_to: str | None) -> bool:
    if date_from is not None and date < date_from:
        return False
    if date_to is not None and date > date_to:
        return False
    return True

def _tag_keywords(criteria: SearchCriteria) -> list[str]:
    kws = criteria.tag_keywords or []
    out: list[str] = []
    for k in kws:
        k2 = (k or "").strip().strip("\u3000")
        if k2:
            out.append(k2.casefold())
    return out

def _col_value_str(r: MasterRecord, col: str) -> str | None:
    """並べ替え対象列の値（文字列列は '' を取り得る、数値列は None）"""
    if col == "情報グループ#1":
        return r.group1 or ""
    if col == "情報グループ#2":
        return r.group2 or ""
    if col == "タグ":
        return ",".join(r.tags) if r.tags else ""
    if col == "タイトル":
        return r.title or ""
    if col == "名前":
        return r.name or ""
    if col == "URL":
        return r.url or ""
    if col == "日時":
        return r.date or ""
    if col == "登録ID":
        return r.reg_id or ""
    # "No" は数値列 → None を返す
    return None


# -----------------------------
# 本体
# -----------------------------
@dataclass(slots=True)
class QueryEngine:
    """検索・並べ替え・ページング"""

    # ---- Filter ----
    def filter(self, records: List[MasterRecord], criteria: SearchCriteria) -> List[MasterRecord]:
        df = _trim_cf_or_none(criteria.date_from)
        dt = _trim_cf_or_none(criteria.date_to)
        g1 = _trim_cf_or_none(criteria.group1)
        g2 = _trim_cf_or_none(criteria.group2)
        title_sub = _trim_cf_or_none(criteria.title_substr)
        name_sub  = _trim_cf_or_none(criteria.name_substr)
        tag_kws   = _tag_keywords(criteria)

        out: list[MasterRecord] = []
        for r in records:
            # 日時
            if not _date_in_range(r.date, df, dt):
                continue
            # G#1/G#2 完全一致（大小無視）
            if g1 is not None and _cf(r.group1) != g1:
                continue
            if g2 is not None and _cf(r.group2) != g2:
                continue
            # タイトル/名前 部分一致（大小無視）
            if title_sub is not None and not _match_contains(_cf(r.title), title_sub):
                continue
            if name_sub is not None and not _match_contains(_cf(r.name), name_sub):
                continue
            # タグ 部分一致 AND（行のタグ文字列に部分一致）
            if tag_kws:
                hay = ",".join(r.tags).casefold()
                if not all(kw in hay for kw in tag_kws):
                    continue
            out.append(r)
        return out

    # ---- Sort ----
    def sort(self, records: List[MasterRecord], spec: SortSpec) -> List[MasterRecord]:
        col = spec.column
        asc = spec.ascending

        # 数値列（No）は単純に数値で、同値は reg_id 昇順で安定
        if col == "No":
            if asc:
                return sorted(records, key=lambda r: (r.no, r.reg_id))
            else:
                # reg_id を先に昇順で安定化 → no を降順
                tmp = sorted(records, key=lambda r: r.reg_id)
                return sorted(tmp, key=lambda r: r.no, reverse=True)

        # それ以外は「文字列列」扱い（URLは None→""）
        def val(r: MasterRecord) -> str:
            v = _col_value_str(r, col)
            return v if v is not None else ""

        # 空値の扱い：昇順=末尾／降順=先頭
        empties = [r for r in records if val(r) == ""]
        nonempties = [r for r in records if val(r) != ""]

        if asc:
            # 非空は primary(casefold) 昇順、タイブレークは reg_id 昇順
            non_sorted = sorted(nonempties, key=lambda r: (_cf(val(r)), r.reg_id))
            emp_sorted = sorted(empties, key=lambda r: r.reg_id)  # 空同士は reg_id 昇順
            return non_sorted + emp_sorted
        else:
            # 空を先頭に固定 → 残りは primary 降順（タイブレーク reg_id 昇順）
            emp_sorted = sorted(empties, key=lambda r: r.reg_id)
            # タイブレーク維持のため：先に reg_id 昇順で安定化 → primary を降順
            tmp = sorted(nonempties, key=lambda r: r.reg_id)
            non_sorted = sorted(tmp, key=lambda r: _cf(val(r)), reverse=True)
            return emp_sorted + non_sorted

    # ---- Paginate ----
    def paginate(self, records: List[MasterRecord], req: PageRequest) -> Page[MasterRecord]:
        total = len(records)
        page = max(1, req.page)
        size = max(1, req.size)
        start = (page - 1) * size
        end = start + size
        items = records[start:end]
        total_pages = (total + size - 1) // size
        return Page(items=items, total=total, page=page, size=size, total_pages=total_pages)
