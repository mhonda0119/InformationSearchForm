# masterlist/csv_repository.py
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import List
import csv, os

from .models import MasterRecord
from .csv_codec import encode as encode_row, decode as decode_row

@dataclass(slots=True)
class CsvRepository:
    path: Path
    encoding: str = "utf-8-sig"
    lineterminator: str = "\n"

    def _ensure_parent_dir(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _open_reader(self):
        return self.path.open("r", encoding=self.encoding, newline="")

    def _open_writer(self, mode: str):
        return self.path.open(mode, encoding=self.encoding, newline="")

    def load_all(self) -> List[MasterRecord]:
        if not self.path.exists():
            return []
        records: List[MasterRecord] = []
        with self._open_reader() as f:
            reader = csv.reader(f)
            for row in reader:
                if not row:
                    continue  # 空行スキップ
                records.append(decode_row(row))
        return records

    def save_all(self, records: List[MasterRecord]) -> None:
        self._ensure_parent_dir()
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        with tmp.open("w", encoding=self.encoding, newline="") as f:
            w = csv.writer(
                f, quoting=csv.QUOTE_ALL, doublequote=True, lineterminator=self.lineterminator
            )
            for rec in records:
                w.writerow(encode_row(rec))
        os.replace(tmp, self.path)  # 原子的置換

    def append(self, record: MasterRecord) -> None:
        self._ensure_parent_dir()
        with self._open_writer("a") as f:
            w = csv.writer(
                f, quoting=csv.QUOTE_ALL, doublequote=True, lineterminator=self.lineterminator
            )
            w.writerow(encode_row(record))
