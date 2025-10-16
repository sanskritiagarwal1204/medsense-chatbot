from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import joblib
import pandas as pd

@dataclass
class VectorStore:
    path: str = "store"

    def _dir(self) -> Path:
        from .utils import project_root
        d = project_root() / self.path
        d.mkdir(parents=True, exist_ok=True)
        return d

    def save(self, name: str, obj):
        d = self._dir()
        joblib.dump(obj, d / f"{name}.joblib")

    def load(self, name: str):
        d = self._dir()
        p = d / f"{name}.joblib"
        if not p.exists():
            return None
        return joblib.load(p)

    def save_chunks(self, df: pd.DataFrame, name: str = "chunks"):
        d = self._dir()
        df.to_parquet(d / f"{name}.parquet", index=False)

    def load_chunks(self, name: str = "chunks"):
        d = self._dir()
        p = d / f"{name}.parquet"
        if not p.exists():
            return None
        return pd.read_parquet(p)
