import pytest
from masterlist.validator import Validator, ValidationError, ERR_REQUIRED, ERR_GROUP_MISMATCH, normalize_tags
from masterlist.group_rules import GroupRules
from masterlist.models import RecordInput, MasterRecord

def V():
    return Validator(rules=GroupRules.default())

# --- タグ正規化 ---
def test_normalize_tags_dedup_and_trim_and_fullwidth_comma():
    raw = "AI, ai ,Ai ,  品質保証 , CANoe,ＣＡＮｏｅ, 、 , , "
    assert normalize_tags(raw) == ["AI", "品質保証", "CANoe"]

# --- 必須チェック ---
def test_validate_required_fields():
    v = V()
    with pytest.raises(ValidationError) as e:
        v.validate_input(RecordInput(group1="制御開発業務", group2="CAN", tags_raw="AI", title="  ", name="山田"))
    assert e.value.field == "title" and e.value.code == ERR_REQUIRED

    with pytest.raises(ValidationError) as e2:
        v.validate_input(RecordInput(group1="制御開発業務", group2="CAN", tags_raw="AI", title="T", name=" \u3000 "))
    assert e2.value.field == "name" and e2.value.code == ERR_REQUIRED

# --- グループ妥当性 ---
def test_validate_group_mismatch():
    v = V()
    with pytest.raises(ValidationError) as e:
        v.validate_input(RecordInput(group1="制御開発業務", group2="福利厚生", tags_raw="", title="T", name="N"))
    assert e.value.field == "group" and e.value.code == ERR_GROUP_MISMATCH

# --- 正常系：表記丸め＆tags_raw 整形 ---
def test_validate_happy_path():
    v = V()
    inp = RecordInput(
        group1=" 制 御　開 発 業 務 ",   # 中間/全角空白混じりでもOK
        group2=" ｃ ａ ｎ ",            # "CAN" と同一視
        tags_raw=" AI ,  品質保証 ,CANoe,ＣＡＮｏｅ ",
        title="  Tips  ",
        name="  山田太郎　",
        url="  https://ex.com  "
    )
    out = v.validate_input(inp)
    assert out.group1 == "制御開発業務" and out.group2 == "CAN"
    assert out.tags_raw == "AI,品質保証,CANoe"
    assert out.title == "Tips" and out.name == "山田太郎"
    assert out.url == "https://ex.com"

# --- ID 一意チェック ---
def test_check_id_unique():
    v = V()
    records = [
        MasterRecord(1,"制御開発業務","CAN",["AI"],"t","n",None,"2025_10_19","20251019120000-0001"),
    ]
    assert v.check_id_unique("20251019120000-0002", records) is True
    assert v.check_id_unique("20251019120000-0001", records) is False
