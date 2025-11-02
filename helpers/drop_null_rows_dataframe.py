from langflow.custom import Component
from langflow.io import DataFrameInput, StrInput, Output
import pandas as pd
import numpy as np

class DropNullRowsComponent(Component):
    display_name: str = "Drop Null and Empty Rows"
    description: str = "**Custom** - Drops rows with null or empty/whitespace values in specified columns."
    name: str = "drop_null_and_empty_rows"
    icon: str = "copy-minus"

    inputs = [
        DataFrameInput(
            name="dataframe_input",
            display_name="DataFrame",
            info="The pandas DataFrame to process.",
        ),
        StrInput(
            name="columns_to_check",
            display_name="Columns to check",
            info="A comma-separated list of column names to check for null and empty/whitespace values. Leave empty to check all columns.",
            value="",
        ),
    ]

    outputs = [
        Output(name="output_df", display_name="Output DataFrame", method="drop_null_rows"),
    ]

    def drop_null_rows(self) -> pd.DataFrame:
        """
        Removes rows with null or empty/whitespace values based on the specified columns.
        """
        input_df = self.dataframe_input.copy()  # Use a copy to avoid modifying the original DataFrame
        cols_str = self.columns_to_check

        if not isinstance(input_df, pd.DataFrame):
            raise TypeError("Input must be a pandas DataFrame.")

        # Split the comma-separated string into a list of column names
        cols = [col.strip() for col in cols_str.split(',')] if cols_str else None

        # --- New Logic to handle empty strings ---
        # If specific columns are targeted, replace empty strings within those columns
        if cols:
            for col in cols:
                if col in input_df.columns:
                    # Replace empty strings and strings with only whitespace
                    input_df[col] = input_df[col].replace(r'^\s*$', np.nan, regex=True)
        else:
            # If all columns are being checked, replace empty strings across the entire DataFrame
            input_df.replace(r'^\s*$', np.nan, regex=True, inplace=True)

        # Now, `dropna()` will correctly find both original nulls and the newly created `np.nan`s
        if cols:
            processed_df = input_df.dropna(subset=cols)
        else:
            processed_df = input_df.dropna()
        
        # Reset the index of the resulting DataFrame to ensure it's contiguous
        processed_df = processed_df.reset_index(drop=True)

        return processed_df