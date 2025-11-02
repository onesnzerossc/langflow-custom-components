# custom_components/helpers/chunk_dataframe.py
from langflow.custom import Component
from langflow.io import DataFrameInput, IntInput
from langflow.template import Output
from langflow.schema import Data
import pandas as pd
import json

class ChunkDataFrameComponent(Component):
    display_name = "Chunk DataFrame"
    description = "**Custom** - Split a DataFrame into fixed-size batches (Loop compatible)"
    icon = "split"
    name = "ChunkDataFrame"

    inputs = [
        DataFrameInput(name="df", display_name="DataFrame", required=True),
        IntInput(name="batch_size", display_name="Batch Size", value=5, required=True),
    ]

    outputs = [
        Output(name="batches", display_name="Batches (Data)", method="build_batches"),
        Output(name="num_batches", display_name="Num Batches", method="build_num_batches"),
        Output(name="preview", display_name="Preview (JSON)", method="build_preview"),
    ]

    _cache_batches: list[pd.DataFrame] | None = None

    # ---------- helpers ----------
    def _to_dataframe(self, x) -> pd.DataFrame:
        if isinstance(x, pd.DataFrame):
            return x
        if isinstance(x, dict) and "records" in x:
            return pd.DataFrame(x["records"])
        if hasattr(x, "data") and isinstance(x.data, dict) and "records" in x.data:
            return pd.DataFrame(x.data["records"])
        return pd.DataFrame(x)

    def _compute_chunks(self) -> list[pd.DataFrame]:
        df = self._to_dataframe(self.df)
        try:
            bs = int(self.batch_size)
        except Exception:
            bs = 1
        if bs < 1:
            bs = 1

        n = len(df)
        chunks: list[pd.DataFrame] = []
        for i in range(0, n, bs):
            chunks.append(df.iloc[i:i + bs].copy())

        self._cache_batches = chunks
        return chunks

    def _ensure_chunks(self) -> list[pd.DataFrame]:
        if self._cache_batches is None:
            self._compute_chunks()
        return self._cache_batches if isinstance(self._cache_batches, list) else []

    # ---------- outputs ----------
    def build_batches(self) -> Data:
        """
        Single Data object with one record per chunk.
        Each record has: chunk_index, size, chunk (list of dicts), chunk_json (string).
        """
        chunks = self._ensure_chunks()
        records = []
        for idx, c in enumerate(chunks):
            recs = c.to_dict(orient="records")
            records.append(
                {
                    "chunk_index": idx,
                    "size": len(recs),
                    "chunk": recs,  # list of dicts
                    "chunk_json": json.dumps(recs, ensure_ascii=False),
                }
            )
        return Data(data={"records": records})

    def build_num_batches(self) -> int:
        return len(self._ensure_chunks())

    def build_preview(self) -> str:
        try:
            chunks = self._ensure_chunks()
            records = [c.to_dict(orient="records") for c in chunks]
            return json.dumps(records, indent=2, ensure_ascii=False)
        except Exception as e:
            return f"<preview error: {e}>"
