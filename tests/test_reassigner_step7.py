# tests/test_reassigner_step7.py
from masterlist.reassigner import Reassigner
from masterlist.models import MasterRecord

def rec(no, rid):  # 最小フィールドで十分（他はダミー）
    return MasterRecord(
        no=no, group1="G1", group2="G2", tags=[],
        title="t", name="n", url=None, date="2025_10_19", reg_id=rid
    )

def dataset_unsorted():
    # reg_id の並び: b < c < d < e < f < g
    return [
        rec(10, "20251019120005-0003"),  # e
        rec( 2, "20251019120002-0001"),  # b
        rec(99, "20251019120007-0004"),  # g
        rec( 1, "20251019120003-0001"),  # c
        rec( 5, "20251019120004-0009"),  # d
        rec( 7, "20251019120006-0000"),  # f
    ]

def test_inplace_sort_and_renumber():
    rs = Reassigner()
    recs = dataset_unsorted()
    rs.by_reg_id_asc_inplace(recs)

    # reg_id 昇順に並び、No が 1..N へ再採番される
    rids = [r.reg_id for r in recs]
    nos  = [r.no for r in recs]
    assert rids == [
        "20251019120002-0001",
        "20251019120003-0001",
        "20251019120004-0009",
        "20251019120005-0003",
        "20251019120006-0000",
        "20251019120007-0004",
    ]
    assert nos == [1, 2, 3, 4, 5, 6]

def test_new_list_version_keeps_original_and_returns_sorted():
    rs = Reassigner()
    original = dataset_unsorted()
    new_list = rs.by_reg_id_asc_new(original)

    # 新リストは並び替え＆再採番、元リストは不変
    assert [r.reg_id for r in new_list] != [r.reg_id for r in original]
    assert [r.no for r in new_list] == [1, 2, 3, 4, 5, 6]
    # 元はそのまま
    assert [r.no for r in original] == [10, 2, 99, 1, 5, 7]

def test_empty_and_single_are_safe():
    rs = Reassigner()
    empty = []
    rs.by_reg_id_asc_inplace(empty)
    assert empty == []

    single = [rec(42, "20251019120000-0001")]
    rs.by_reg_id_asc_inplace(single)
    assert single[0].no == 1 and single[0].reg_id == "20251019120000-0001"

def test_duplicate_reg_id_is_deterministic():
    # 仕様上は一意だが、重複があっても元の添字で安定化されることを確認
    rs = Reassigner()
    a = rec(5, "20251019120000-0001")
    b = rec(6, "20251019120000-0001")  # 重複
    c = rec(7, "20251019120000-0002")
    lst = [c, b, a]  # わざと順不同
    rs.by_reg_id_asc_inplace(lst)

    # 重複IDは元の相対順（b→a）を保持、Noは連番
    assert [r.reg_id for r in lst] == [
        "20251019120000-0001", "20251019120000-0001", "20251019120000-0002"
    ]
    assert [r.no for r in lst] == [1, 2, 3]
