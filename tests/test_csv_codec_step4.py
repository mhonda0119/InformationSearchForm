# tests/test_csv_codec_step4.py
import csv, io
from masterlist.csv_codec import encode, decode
from masterlist.models import MasterRecord

def record_sample() -> MasterRecord:
    return MasterRecord(
        no=12, group1="制御開発業務", group2="CAN",
        tags=['AI', '品質保証', 'CANoe'],
        title='彼は "Hello, world" と言った\n次の行',
        name="山田太郎",
        url="https://example.com",
        date="2025_10_19",
        reg_id="20251019162307-4821",
    )

def test_encode_column_order_and_types():
    rec = record_sample()
    row = encode(rec)
    assert row[0] == "12"
    assert row[1:4] == ["制御開発業務", "CAN", "AI,品質保証,CANoe"]
    assert row[4] == '彼は "Hello, world" と言った\n次の行'
    assert row[6] == "https://example.com"
    assert row[8] == "20251019162307-4821"

def test_decode_basic_and_url_none():
    row = ["1","制御開発業務","CAN","AI","","山田", "", "2025_10_19", "20251019120000-0001"]
    rec = decode(row)
    assert rec.no == 1 and rec.url is None and rec.tags == ["AI"]

def test_roundtrip_with_csv_module_quote_all_and_doublequote():
    rec = record_sample()
    buf = io.StringIO(newline="")  # Windows対応
    w = csv.writer(buf, quoting=csv.QUOTE_ALL, doublequote=True, lineterminator="\n")
    w.writerow(encode(rec))

    buf.seek(0)
    r = csv.reader(buf)
    row = next(r)
    rec2 = decode(row)

    # 完全一致（encode/decodeの往復）
    assert rec2 == rec

def test_decode_len_and_no_errors():
    # 列数エラー
    try:
        decode(["only","8","cols","...", "", "", "", "",])  # 8要素
        assert False, "should raise"
    except ValueError:
        pass

    # No が整数でない
    try:
        decode(["x","制御開発業務","CAN","AI","","山田","","2025_10_19","2025101912-0001"])
        assert False, "should raise"
    except ValueError:
        pass
