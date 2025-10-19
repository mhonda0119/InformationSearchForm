from masterlist.models import MasterRecord, RecordInput, SearchCriteria, SortSpec, PageRequest, Page
from masterlist.constants import COLUMN_ORDER

def test_column_order():
    assert COLUMN_ORDER == [
        "No", "情報グループ#1", "情報グループ#2", "タグ",
        "タイトル", "名前", "URL", "日時", "登録ID"
    ]

def test_master_record_basic():
    rec = MasterRecord(
        no=1, group1="制御開発業務", group2="CAN",
        tags=["AI", "品質保証"], title="Tips", name="山田太郎",
        url=None, date="2025_10_19", reg_id="20251019162307-4821"
    )
    assert rec.no == 1
    assert rec.tags == ["AI", "品質保証"]

def test_record_input_default_url_none():
    inp = RecordInput(group1="制御開発業務", group2="CAN",
                      tags_raw="AI, CAN", title="Tips", name="山田")
    assert inp.url is None

def test_search_criteria_defaults():
    c = SearchCriteria()
    assert c.date_from is None and c.tag_keywords is None

def test_page_request_and_page_generic():
    pr = PageRequest(page=1, size=50)
    pg = Page[int](items=[1,2,3], total=3, page=1, size=50, total_pages=1)
    assert pr.page == 1 and pg.items == [1,2,3]
