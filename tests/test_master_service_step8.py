# tests/test_master_service_step8.py
from pathlib import Path
from datetime import datetime, timezone, timedelta
import random

from masterlist.master_service import MasterService, NotFoundError
from masterlist.csv_repository import CsvRepository
from masterlist.group_rules import GroupRules
from masterlist.validator import Validator, normalize_tags
from masterlist.id_generator import IdGenerator
from masterlist.query_engine import QueryEngine
from masterlist.reassigner import Reassigner
from masterlist.models import RecordInput, SearchCriteria, SortSpec, PageRequest

class FixedRng(random.Random):
    def __init__(self, seq): self.seq=list(seq); super().__init__()
    def randrange(self, n): return self.seq.pop(0) if self.seq else 0

def svc(tmp_path: Path, rng_seq=(1234,)):
    repo = CsvRepository(path=tmp_path/"master.csv")
    rules = GroupRules.default()
    validator = Validator(rules=rules)
    idg = IdGenerator(rng=FixedRng(rng_seq))
    query = QueryEngine()
    reassign = Reassigner()
    return MasterService(repo, validator, idg, query, reassign)

def test_add_then_search_and_persist(tmp_path: Path):
    ms = svc(tmp_path, rng_seq=(12, 34, 56))

    # 追加1
    inp1 = RecordInput(" 制 御　開 発 業 務 ", " ｃ ａ ｎ ", "AI,  品質保証  ", "Tips", "山田太郎", None)
    r1 = ms.add(inp1, now=datetime(2025,10,19,12,34,56, tzinfo=timezone(timedelta(hours=9))))
    assert r1.no == 1 and r1.group1 == "制御開発業務" and r1.group2 == "CAN"
    assert r1.tags == ["AI","品質保証"]
    assert r1.date == "2025_10_19" and r1.reg_id.endswith("-0012")

    # 追加2（古い時刻で登録IDが小さくなる → No が再採番で前に入る）
    inp2 = RecordInput("制御開発業務", "CAN", "CANoe", "入門", "Yamada", "")
    r2 = ms.add(inp2, now=datetime(2025,10,18,9,0,0, tzinfo=timezone(timedelta(hours=9))))
    # 再読込して確認（登録ID昇順→No再採番）
    all_after = ms.load()
    assert [r.no for r in all_after] == [1,2]
    # 小さい登録ID(r2)がNo=1、r1がNo=2 になっているはず
    assert all_after[0].reg_id == r2.reg_id and all_after[1].reg_id == r1.reg_id

    # 検索（タイトル部分一致・ソート・ページング）
    page = ms.search(
        SearchCriteria(title_substr="入門"),
        SortSpec(column="登録ID", ascending=True),
        PageRequest(page=1, size=10),
    )
    assert page.total == 1 and page.items[0].title == "入門"

def test_delete_then_renumber(tmp_path: Path):
    ms = svc(tmp_path, rng_seq=(1,2,3))
    a = ms.add(RecordInput("制御開発業務","CAN","A","T1","N1",None),
               now=datetime(2025,10,19,9,0,0,tzinfo=timezone(timedelta(hours=9))))
    b = ms.add(RecordInput("制御開発業務","CAN","B","T2","N2",None),
               now=datetime(2025,10,19,10,0,0,tzinfo=timezone(timedelta(hours=9))))
    c = ms.add(RecordInput("制御開発業務","CAN","C","T3","N3",None),
               now=datetime(2025,10,19,11,0,0,tzinfo=timezone(timedelta(hours=9))))

    # 現在 No は登録ID昇順で 1..3
    all_before = ms.load()
    assert [r.no for r in all_before] == [1,2,3]

    # 真ん中(b)を削除 → No は 1,2 へ再採番
    ms.delete(b.reg_id)
    all_after = ms.load()
    assert [r.no for r in all_after] == [1,2]
    # 残った2件の reg_id が昇順になっている
    assert all_after[0].reg_id < all_after[1].reg_id

def test_delete_not_found(tmp_path: Path):
    ms = svc(tmp_path)
    try:
        ms.delete("no-such-id")
        assert False, "NotFoundError expected"
    except NotFoundError:
        pass
