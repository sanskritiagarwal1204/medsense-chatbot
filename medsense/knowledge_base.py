from dataclasses import dataclass
import pandas as pd
from pathlib import Path
from .utils import project_root

@dataclass
class KnowledgeBase:
    data_path: str = "data/medical_knowledge.csv"

    def load(self) -> pd.DataFrame:
        base_dir = project_root()
        path = base_dir / self.data_path
        if not path.exists():
            raise FileNotFoundError(f"Knowledge base not found at {path.resolve()}")
        df = pd.read_csv(path)
        # Allow optional columns url, updated
        for col in ["id","topic","text","source"]:
            if col not in df.columns:
                raise ValueError(f"Knowledge base missing required column: {col}")
        return df
