"""Base class for file readers."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional
import pandas as pd


class BaseReader(ABC):
    """Abstract base class for file readers."""

    @abstractmethod
    def read(self, file_path: Path, **kwargs) -> pd.DataFrame:
        """
        Read a file and return a pandas DataFrame.

        Args:
            file_path: Path to the file to read
            **kwargs: Additional reader-specific options

        Returns:
            pandas DataFrame with the file contents
        """
        pass

    @abstractmethod
    def can_read(self, file_path: Path) -> bool:
        """
        Check if this reader can handle the given file.

        Args:
            file_path: Path to the file

        Returns:
            True if this reader can handle the file
        """
        pass
