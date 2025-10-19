# masterlist/master_service.py
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

from .models import MasterRecord, RecordInput, SearchCriteria, SortSpec, PageRequest, Page
from .csv_repository import CsvRepository
from .validator import Validator, normalize_tags
from .id_generator import IdGenerator
from .query_engine import QueryEngine
from .reassigner import Reassigner

class NotFoundError(Exception):
    def __init__(self, reg_id: str):
        super().__init__(f"Record not found: reg_id={reg_id}")
        self.reg_id = reg_id

def _fmt_date_y_und_m_und_d(dt: datetime) -> str:
    # 'YYYY_MM_DD' へ
    return dt.strftime("%Y_%m_%d")

@dataclass(slots=True)
class MasterService:
    repo: CsvRepository
    validator: Validator
    id_gen: IdGenerator
    query: QueryEngine
    reassigner: Reassigner

    # --- 読み込み ---
    def load(self) -> List[MasterRecord]:
        return self.repo.load_all()

    # --- 検索 ---
    def search(self, criteria: SearchCriteria, sort: SortSpec, page_req: PageRequest) -> Page[MasterRecord]:
        recs = self.repo.load_all()
        filtered = self.query.filter(recs, criteria)
        sorted_ = self.query.sort(filtered, sort)
        return self.query.paginate(sorted_, page_req)

    # --- 追加 ---
    def add(self, input: RecordInput, now: Optional[datetime] = None) -> MasterRecord:
        # 1) 入力検証・整形（g1/g2 表示表記、tags_raw 整形）
        vin = self.validator.validate_input(input)

        # 2) 既存の読み込み
        records = self.repo.load_all()
        exist_ids = {r.reg_id for r in records}

        # 3) 登録ID発行（衝突回避付き）
        reg_id = self.id_gen.generate_unique(existing=exist_ids, now=now)

        # 4) 日付（YYYY_MM_DD）
        #    now が None の場合は id_gen.tz の現在時刻、aware の場合は tz へ変換
        base_now = now
        if base_now is None:
            # IdGenerator の tz で現在時刻
            base_now = datetime.now(self.id_gen.tz)
        elif base_now.tzinfo is not None:
            base_now = base_now.astimezone(self.id_gen.tz)
        date_str = _fmt_date_y_und_m_und_d(base_now)

        # 5) タグ list へ（normalize_tags は Step2 実装）
        tags_list = normalize_tags(vin.tags_raw)

        # 6) 新規 MasterRecord（No は後で確定）
        new = MasterRecord(
            no=0,  # dummy
            group1=vin.group1,
            group2=vin.group2,
            tags=tags_list,
            title=vin.title,
            name=vin.name,
            url=vin.url,
            date=date_str,
            reg_id=reg_id,
        )

        # 7) 再採番（登録ID昇順→No=1..N）して保存
        new_list = self.reassigner.by_reg_id_asc_new(records + [new])
        self.repo.save_all(new_list)

        # 8) 追加したレコード（No 確定版）を返す
        #    reg_id はユニークなので一意に見つかる
        for r in new_list:
            if r.reg_id == reg_id:
                return r
        # 理論上ここには来ない
        raise RuntimeError("Added record not found after save.")

    # --- 削除 ---
    def delete(self, reg_id: str) -> None:
        records = self.repo.load_all()
        before = len(records)
        records = [r for r in records if r.reg_id != reg_id]
        if len(records) == before:
            raise NotFoundError(reg_id)
        # in-place 再採番→保存
        self.reassigner.by_reg_id_asc_inplace(records)
        self.repo.save_all(records)
