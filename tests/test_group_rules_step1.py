from masterlist.group_rules import GroupRules

def _rules():
    return GroupRules.default()

def test_is_valid_true_pairs():
    r = _rules()
    assert r.is_valid("制御開発業務", "CAN")
    assert r.is_valid("制御開発業務", "ソフトウェア開発")
    assert r.is_valid("制御開発業務以外", "福利厚生")

def test_is_valid_false_pairs():
    r = _rules()
    assert not r.is_valid("制御開発業務", "福利厚生")
    assert not r.is_valid("謎カテゴリ", "CAN")
    assert not r.is_valid("制御開発業務以外", "特許")

def test_normalization_trim_nfkc_casefold():
    r = _rules()
    # 前後スペース・全角スペース
    assert r.is_valid("  制御開発業務　", "  can  ")  # "can" → NFKC+casefoldで "can"、辞書は "CAN"
    # 表記丸め（正規表記への変換）
    g1g2 = r.canonicalize("  制 御 開 発 業 務  ", "  ｃａｎ  ")
    assert g1g2 == ("制御開発業務", "CAN")

def test_allowed_lists():
    r = _rules()
    g1set = r.allowed_g1()
    assert "制御開発業務" in g1set and "制御開発業務以外" in g1set

    g2set = r.allowed_g2("制御開発業務")
    assert {"ソフトウェア開発", "品質保証", "特許", "CAN", "パワトレ"} <= g2set
