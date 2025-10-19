GROUP1_ALLOWED = (
    "制御開発業務",
    "制御開発業務以外",
)

GROUP2_BY_G1 = {
    "制御開発業務": {"ソフトウェア開発", "品質保証", "特許", "CAN", "パワトレ"},
    "制御開発業務以外": {"福利厚生", "社内規則", "出退勤", "経費", "工数", "AI", "人員配置", "教育", "ボランティア", "レンタル"},
}

import unicodedata, re
_WS = re.compile(r"\s+", flags=re.UNICODE)

def _norm(s: str) -> str:
    #"""
    #入力を比較用に正規化：
    #  - NFKC で互換正規化（全角英数→半角など）
    #   - すべての Unicode 空白を除去（内部スペースも消す）
    #  - casefold で大小無視
    #"""
    s = unicodedata.normalize("NFKC", s)
    s = _WS.sub("", s)            # 内部・前後を含め空白全除去
    return s.casefold()

# 正規化キー -> 正規（表示）表記
CANON_G1 = { _norm(g1): g1 for g1 in GROUP1_ALLOWED }
CANON_G2_BY_G1 = {
    _norm(g1): { _norm(g2): g2 for g2 in g2s }
    for g1, g2s in GROUP2_BY_G1.items()
}

from dataclasses import dataclass
from typing import Optional, Set, Dict

@dataclass(slots=True)
class GroupRules:
    # 内部辞書（正規化済みキーで照合、値は表示表記）
    canon_g1: Dict[str, str]
    canon_g2_by_g1: Dict[str, Dict[str, str]]

    @classmethod
    def default(cls) -> "GroupRules":
        return cls(canon_g1=CANON_G1, canon_g2_by_g1=CANON_G2_BY_G1)

    def is_valid(self, g1: str, g2: str) -> bool:
        n1 = _norm(g1)
        n2 = _norm(g2)
        if n1 not in self.canon_g1:
            return False
        g2map = self.canon_g2_by_g1.get(n1, {})
        return n2 in g2map

    def canonicalize(self, g1: str, g2: str) -> Optional[tuple[str, str]]:
        """入力を正規化し、辞書の正規表記（表示表記）へ丸める。未登録なら None。"""
        n1 = _norm(g1)
        n2 = _norm(g2)
        g1_disp = self.canon_g1.get(n1)
        if not g1_disp:
            return None
        g2_disp = self.canon_g2_by_g1.get(n1, {}).get(n2)
        if not g2_disp:
            return None
        return (g1_disp, g2_disp)

    def allowed_g1(self) -> Set[str]:
        """表示表記（正規表記）の #1 値集合"""
        return set(self.canon_g1.values())

    def allowed_g2(self, g1: str) -> Set[str]:
        """表示表記（正規表記）の #2 値集合"""
        n1 = _norm(g1)
        g2map = self.canon_g2_by_g1.get(n1)
        return set(g2map.values()) if g2map else set()
