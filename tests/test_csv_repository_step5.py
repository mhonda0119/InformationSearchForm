# tests/test_csv_repository_step5.py
import csv, io
from pathlib import Path

from masterlist.csv_repository import CsvRepository
from masterlist.models import MasterRecord

def sample_record(no=1) -> MasterRecord:
    return MasterRecord(
        no=no, group1="制御開発業務", group2="CAN",
        tags=["AI","品質保証",'CANoe'],
        title='彼は "Hello, world" と言った\n次の行',
        name="山田太郎",
        url="https://example.com" if no % 2 else None,
        date="2025_10_19",
        reg_id=f"2025101912000{no:01d}-1234",
    )

def test_load_all_returns_empty_if_file_missing(tmp_path: Path):
    repo = CsvRepository(path=tmp_path/"master_data.csv")
    assert repo.load_all() == []

def test_save_all_then_load_roundtrip(tmp_path: Path):
    path = tmp_path/"master_data.csv"
    repo = CsvRepository(path=path)
    records = [sample_record(1), sample_record(2)]
    repo.save_all(records)
    loaded = repo.load_all()
    assert loaded == records

def test_save_writes_bom_and_quote_all(tmp_path: Path):
    path = tmp_path/"master_data.csv"
    repo = CsvRepository(path=path)
    repo.save_all([sample_record(1)])

    # BOMの確認（バイナリ）
    data = path.read_bytes()
    assert data.startswith(b"\xef\xbb\xbf")

    # テキストで読みなおして先頭が `"`（常時クォート）で始まること
    txt = path.read_text(encoding="utf-8-sig")
    assert txt.splitlines()[0].startswith('"')

def test_append_adds_one_line_in_quote_all(tmp_path: Path):
    path = tmp_path/"master_data.csv"
    repo = CsvRepository(path=path)

    r1, r2 = sample_record(1), sample_record(2)
    repo.append(r1)
    repo.append(r2)

    # CSVとして2レコードであることを検証（改行を含むフィールドがあるため splitlines() は不可）
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        parsed = list(reader)
    assert len(parsed) == 2
    assert parsed[0][0] == "1" and parsed[1][0] == "2"  # 先頭列Noの確認

    loaded = repo.load_all()
    assert loaded == [r1, r2]

def test_save_all_is_atomic(tmp_path: Path, monkeypatch):
    # os.replace をスパイして呼び出されることだけ検証（簡易）
    path = tmp_path/"master_data.csv"
    repo = CsvRepository(path=path)
    called = {"ok": False}
    real_replace = __import__("os").replace
    def fake_replace(src, dst):
        called["ok"] = True
        return real_replace(src, dst)
    monkeypatch.setattr(__import__("os"), "replace", fake_replace)

    repo.save_all([sample_record(1)])
    assert called["ok"] is True
