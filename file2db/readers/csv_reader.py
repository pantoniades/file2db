"""CSV file reader implementation."""

from pathlib import Path
from typing import Optional
import pandas as pd
from file2db.readers.base import BaseReader


class CSVReader(BaseReader):
    """Reader for CSV files."""

    def read(self, file_path: Path, **kwargs) -> pd.DataFrame:
        """
        Read a CSV file and return a pandas DataFrame.

        Args:
            file_path: Path to the CSV file
            **kwargs: Additional pandas read_csv options

        Returns:
            pandas DataFrame with the CSV contents
        """
        return pd.read_csv(file_path, **kwargs)

    def can_read(self, file_path: Path) -> bool:
        """Check if file is a CSV file."""
        return file_path.suffix.lower() == ".csv"
