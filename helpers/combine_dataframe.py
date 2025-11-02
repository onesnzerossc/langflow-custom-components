from langflow.custom import Component
from langflow.io import DataFrameInput
from langflow.template import Output
from langflow.schema import DataFrame
import pandas as pd

class CombineDataFrameComponent(Component):
    display_name = "Combine DataFrame"
    description = "**Custom** - Combine multiple DataFrames into one"
    icon = "merge"
    name = "CombineDataFrame"

    inputs = [
        DataFrameInput(
            name="dataframe_inputs",
            display_name="DataFrame Inputs",
            info="Provide one or more DataFrames",
            is_list=True,
            required=True,
        )
    ]

    outputs = [
        Output(
            name="df_out",
            display_name="DataFrame Output",
            method="build_df",
        )
    ]

    def build_df(self) -> DataFrame:
        dfs = []
        for i, df in enumerate(self.dataframe_inputs or []):
            if isinstance(df, pd.DataFrame):
                dfs.append(df)
            elif isinstance(df, (list, dict)):
                dfs.append(pd.DataFrame(df))
            else:
                to_pd = getattr(df, "to_pandas", None)
                if callable(to_pd):
                    dfs.append(to_pd())
                else:
                    raise TypeError(f"Input #{i+1} is not DataFrame-like: {type(df)}")

        combined = pd.concat(dfs, axis=0, ignore_index=True, sort=False) if dfs else pd.DataFrame()
        #self.status = f"Combined {len(dfs)} DF(s) → {len(combined)} rows × {len(combined.columns)} cols"
        return combined