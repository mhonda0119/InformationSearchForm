import re
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import random

from masterlist.id_generator import IdGenerator, JST

PATTERN = re.compile(r"^\d{14}-\d{4}$")

def test_generate_format_and_zero_padding():
    # rng を固定してゼロ埋めを検証（0 を返す RNG）
    class FixedRng(random.Random):
        def randrange(self, n): return 0

    gen = IdGenerator(rng=FixedRng())
    rid = gen.generate(datetime(2025, 10, 19, 12, 34, 56))  # naive → そのまま扱う
    assert PATTERN.match(rid)
    ts, suffix = rid.split("-")
    assert ts == "20251019123456"
    assert suffix == "0000"

def test_generate_aware_datetime_converted_to_jst():
    gen = IdGenerator()
    # 2025-10-19 07:00:00+00:00 は JST で 16:00:00
    dt_utc = datetime(2025, 10, 19, 7, 0, 0, tzinfo=timezone.utc)
    rid = gen.generate(dt_utc)
    assert rid.startswith("20251019160000-")  # 16:00:00 になる

def test_generate_unique_retries_on_collision():
    class SeqRng(random.Random):
        def __init__(self, seq): self.seq = list(seq); super().__init__()
        def randrange(self, n): return self.seq.pop(0)

    # 1234 を2回返して衝突→その後 9876 を返して成功
    rng = SeqRng([1234, 1234, 9876])
    gen = IdGenerator(rng=rng)

    base = "20251019123456-"
    existing = { base + "1234" }
    rid = gen.generate_unique(existing, now=datetime(2025, 10, 19, 12, 34, 56))
    assert rid == base + "9876"

def test_generate_now_uses_jst_current_time():
    gen = IdGenerator()
    rid = gen.generate()   # 現在JST
    assert PATTERN.match(rid)
