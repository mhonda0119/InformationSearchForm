from masterlist.query_engine import QueryEngine
from masterlist.models import MasterRecord, SearchCriteria, SortSpec, PageRequest

def rec(no, g1, g2, tags, title, name, url, date, rid):
    return MasterRecord(no,g1,g2,tags,title,name,url,date,rid)

def dataset():
    return [
        rec(1,"制御開発業務","CAN",["AI","品質保証","CANoe"],"スロットル Tips","山田太郎","https://ex1","2025_10_18","20251018100000-0001"),
        rec(2,"制御開発業務","特許",["R&D","AI"],"アルゴリズム研究","",               "",               "2025_10_19","20251019100000-0002"),
        rec(3,"制御開発業務以外","福利厚生",["社内","イベント"],"ハロウィン企画","Yamada",None,"2025_10_19","20251019110000-0003"),
        rec(4,"制御開発業務","CAN",["CANoe","試験"],"CANoe入門","yamada",None,"2025_10_20","20251020120000-0004"),
    ]

def test_filter_and_logic_and_date_range_and_casefold():
    q = QueryEngine()
    crit = SearchCriteria(
        date_from="2025_10_19", date_to="2025_10_20",
        group1=" 制御開発業務 ",  # 前後空白
        title_substr="入門".lower(),  # 大小無視（engine側でcasefold）
    )
    out = q.filter(dataset(), crit)
    # 4番のみが該当（19〜20の範囲、G#1=制御開発業務、タイトルに「入門」）
    assert [r.no for r in out] == [4]

def test_filter_tags_partial_and_all_keywords_must_match():
    q = QueryEngine()
    # タグ部分一致AND：「ai」「cano」の両方を含む行
    crit = SearchCriteria(tag_keywords=[" ai ", " CANo "])
    out = q.filter(dataset(), crit)
    # 1: AI,CANoe あり, 2: AIありだが CANoe なし, 4: CANoe ありだが AI なし
    assert [r.no for r in out] == [1]

def test_sort_string_case_insensitive_and_empty_placement():
    q = QueryEngine()
    recs = dataset()
    # 名前（大小無視）昇順、**空は末尾**（仕様）
    out = q.sort(recs, SortSpec(column="名前", ascending=True))
    # 非空: "Yamada"(3) と "yamada"(4) が先（reg_idで 3 -> 4）、次に "山田太郎"(1)、空(2) は最後
    assert [r.no for r in out] == [3, 4, 1, 2]

    # 降順、**空は先頭**（仕様）
    out2 = q.sort(recs, SortSpec(column="名前", ascending=False))
    # 空(2) が先、次に "山田太郎"(1)、最後に "yamada"系（reg_idで 3 -> 4）
    assert [r.no for r in out2] == [2, 1, 3, 4]

def test_sort_tiebreaker_by_reg_id():
    q = QueryEngine()
    # タイトル同一の2件を作り、登録IDで順序が決定的になることを確認
    a = rec(10,"制御開発業務","CAN",[], "同一", "A", None, "2025_10_19", "20251019110000-0002")
    b = rec(11,"制御開発業務","CAN",[], "同一", "B", None, "2025_10_19", "20251019100000-0001")
    out = q.sort([a,b], SortSpec(column="タイトル", ascending=True))
    assert [r.reg_id for r in out] == ["20251019100000-0001","20251019110000-0002"]

def test_paginate_basic():
    q = QueryEngine()
    recs = dataset()
    s = q.sort(recs, SortSpec(column="登録ID", ascending=True))
    page = q.paginate(s, PageRequest(page=2, size=2))
    assert page.total == 4 and page.page == 2 and page.size == 2 and page.total_pages == 2
    assert [r.no for r in page.items] == [3,4]
