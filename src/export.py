import pandas as pd
from pathlib import Path


def to_csv(df: pd.DataFrame, filename: str) -> Path:
    out = Path(__file__).parent.parent / "output" / filename
    out.parent.mkdir(exist_ok=True)
    df.to_csv(out, index=False)
    return out
