# masterlist/id_generator.py
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone as dt_timezone, tzinfo
from typing import Collection, Optional
import random, secrets

# zoneinfo を安全に読み込み（無ければ None）
try:
    from zoneinfo import ZoneInfo as ZoneInfoClass  # クラスを別名で
except Exception:
    ZoneInfoClass = None  # type: ignore

def _get_jst() -> tzinfo:
    """tzdata があれば ZoneInfo('Asia/Tokyo')、無ければ UTC+9 を返す。"""
    if ZoneInfoClass is not None:
        try:
            return ZoneInfoClass("Asia/Tokyo")
        except Exception:
            pass
    return dt_timezone(timedelta(hours=9))  # フォールバック: 固定オフセット

JST: tzinfo = _get_jst()

@dataclass(slots=True)
class IdGenerator:
    tz: tzinfo = JST
    rng: random.Random = secrets.SystemRandom()

    def _ts(self, now: Optional[datetime] = None) -> str:
        """'YYYYMMDDHHMMSS'。awareはJSTへ変換、naiveは渡された通り（JST想定）。"""
        dt = now if now is not None else datetime.now(self.tz)
        if dt.tzinfo is not None:
            dt = dt.astimezone(self.tz)
        return dt.strftime("%Y%m%d%H%M%S")

    def _rand4(self) -> str:
        return f"{self.rng.randrange(10000):04d}"

    def generate(self, now: Optional[datetime] = None) -> str:
        return f"{self._ts(now)}-{self._rand4()}"

    def generate_unique(
        self, existing: Collection[str], now: Optional[datetime] = None, max_retries: int = 8
    ) -> str:
        for _ in range(max_retries):
            rid = self.generate(now)
            if rid not in existing:
                return rid
        raise RuntimeError("Failed to generate unique reg_id after retries")
