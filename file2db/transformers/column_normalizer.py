"""Column name normalization transformer."""

import pandas as pd


class ColumnNormalizer:
    """Normalizes DataFrame column names."""

    @staticmethod
    def normalize(df: pd.DataFrame) -> pd.DataFrame:
        """
        Normalize column names: lowercase, spaces to underscores, remove special chars.

        Args:
            df: DataFrame with columns to normalize

        Returns:
            DataFrame with normalized column names
        """
        df = df.copy()
        df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
        df.columns = df.columns.str.replace("-", "")
        df.columns = df.columns.str.replace(r"[^\w\s]+", "", regex=True)
        return df
