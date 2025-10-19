from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, List

@dataclass(slots=True)
class MasterRecord:
    """
    表示/CSV列順:
      No | 情報グループ#1 | 情報グループ#2 | タグ | タイトル | 名前 | URL | 日時 | 登録ID
    注意:
      - No は削除後に登録ID昇順で 1..N 再採番（後工程）
      - date は 'YYYY_MM_DD' 想定（本ステップでは形式検証しない）
      - reg_id は 'YYYYMMDDHHMMSS-rrrr'
      - tags は正規化済みリスト（本ステップでは整形しない）
    """
    no: int
    group1: str
    group2: str
    tags: List[str]
    title: str
    name: str
    url: Optional[str]
    date: str
    reg_id: str

from dataclasses import dataclass
from typing import Optional

@dataclass(slots=True)
class RecordInput:
    group1: str
    group2: str
    tags_raw: str     # カンマ区切りの生文字列（整形は Step2）
    title: str
    name: str
    url: Optional[str] = None

from dataclasses import dataclass
from typing import Optional, List, Generic, TypeVar

@dataclass(slots=True)
class SearchCriteria:
    # No/登録IDでの検索は提供しない仕様
    date_from: Optional[str] = None   # 'YYYY_MM_DD'
    date_to: Optional[str] = None     # 'YYYY_MM_DD'
    group1: Optional[str] = None
    group2: Optional[str] = None
    title_substr: Optional[str] = None
    name_substr: Optional[str] = None
    tag_keywords: Optional[List[str]] = None    # 例: ["AI", "CAN"]

@dataclass(slots=True)
class SortSpec:
    column: str            # "No" | "情報グループ#1" | ... | "登録ID"
    ascending: bool = True

@dataclass(slots=True)
class PageRequest:
    page: int = 1          # 1-based
    size: int = 50

T = TypeVar("T")

@dataclass(slots=True)
class Page(Generic[T]):
    items: List[T]
    total: int
    page: int
    size: int
    total_pages: int
