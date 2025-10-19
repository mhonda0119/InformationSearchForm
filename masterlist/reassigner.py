# masterlist/reassigner.py
from __future__ import annotations
from dataclasses import dataclass
from typing import List, Tuple
from .models import MasterRecord

@dataclass(slots=True)
class Reassigner:
    """登録ID昇順で整列し、No を 1..N に再採番するユーティリティ。"""

    def _sorted_with_original_index(self, records: List[MasterRecord]) -> List[MasterRecord]:
        # reg_id が万一重複していても、元の添字で安定させる
        # （仕様上は一意だが、歴史データ・手編集などの耐性を確保）
        enumerated = list(enumerate(records))
        enumerated.sort(key=lambda t: (t[1].reg_id, t[0]))
        return [rec for _, rec in enumerated]

    def by_reg_id_asc_inplace(self, records: List[MasterRecord]) -> None:
        """in-place で並べ替え＆再採番（呼び出し後、records 自体が変更される）。"""
        if not records:
            return
        sorted_recs = self._sorted_with_original_index(records)
        # 並べ替え結果を元のリストへ反映（in-place で順序更新）
        records[:] = sorted_recs
        # No を 1..N で再採番
        for i, rec in enumerate(records, start=1):
            rec.no = i

    def by_reg_id_asc_new(self, records: List[MasterRecord]) -> List[MasterRecord]:
        """新しいリストを返す版（元のリストは変更しない）。"""
        if not records:
            return []
        new_list = self._sorted_with_original_index(records)
        # ディープコピーは不要：No の書き換えは新リスト側だけに行う
        sorted_src = self._sorted_with_original_index(records)
        # 元オブジェクトを変更しないように、新しい MasterRecord を生成（tags はコピー）
        new_list: List[MasterRecord] = []
        for i, src in enumerate(sorted_src, start=1):
            new_list.append(
                MasterRecord(
                    no=i,
                    group1=src.group1,
                    group2=src.group2,
                    tags=list(src.tags),
                    title=src.title,
                    name=src.name,
                    url=src.url,
                    date=src.date,
                    reg_id=src.reg_id,
                )
            )
        return new_list
