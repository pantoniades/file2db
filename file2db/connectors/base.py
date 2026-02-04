"""Base class for database connectors."""

from abc import ABC, abstractmethod
from typing import Optional, Dict
import pandas as pd
import sqlalchemy.types as sqltypes


class BaseConnector(ABC):
    """Abstract base class for database connectors."""

    @abstractmethod
    def connect(self, connection_url: str) -> None:
        """
        Establish connection to the database.

        Args:
            connection_url: SQLAlchemy connection URL
        """
        pass

    @abstractmethod
    def insert_data(
        self,
        df: pd.DataFrame,
        table_name: str,
        if_exists: str = "append",
        chunk_size: int = 1000,
        dtype: Optional[Dict[str, sqltypes.TypeEngine]] = None,
    ) -> int:
        """
        Insert DataFrame into database table.

        Args:
            df: DataFrame to insert
            table_name: Name of the target table
            if_exists: What to do if table exists ('fail', 'replace', 'append')
            chunk_size: Number of rows to insert per chunk
            dtype: Dictionary mapping column names to SQLAlchemy types

        Returns:
            Number of rows inserted
        """
        pass

    @abstractmethod
    def close(self) -> None:
        """Close the database connection."""
        pass

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
