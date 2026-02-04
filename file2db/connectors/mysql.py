"""MySQL database connector implementation."""

from typing import Optional, Dict
import pandas as pd
import sqlalchemy
import sqlalchemy.types as sqltypes
from file2db.connectors.base import BaseConnector


class MySQLConnector(BaseConnector):
    """MySQL database connector using SQLAlchemy."""

    def __init__(self):
        """Initialize MySQL connector."""
        self.engine: Optional[sqlalchemy.Engine] = None

    def connect(self, connection_url: str) -> None:
        """
        Establish connection to MySQL database.

        Args:
            connection_url: SQLAlchemy MySQL connection URL
        """
        self.engine = sqlalchemy.create_engine(connection_url, echo=False)

    def insert_data(
        self,
        df: pd.DataFrame,
        table_name: str,
        if_exists: str = "append",
        chunk_size: int = 1000,
        dtype: Optional[Dict[str, sqltypes.TypeEngine]] = None,
    ) -> int:
        """
        Insert DataFrame into MySQL table.

        Args:
            df: DataFrame to insert
            table_name: Name of the target table
            if_exists: What to do if table exists ('fail', 'replace', 'append')
            chunk_size: Number of rows to insert per chunk
            dtype: Dictionary mapping column names to SQLAlchemy types

        Returns:
            Number of rows inserted
        """
        if self.engine is None:
            raise RuntimeError("Not connected to database. Call connect() first.")

        df.to_sql(
            table_name,
            self.engine,
            if_exists=if_exists,
            chunksize=chunk_size,
            index=False,
            dtype=dtype,
        )

        return len(df)

    def close(self) -> None:
        """Close the database connection."""
        if self.engine:
            self.engine.dispose()
            self.engine = None
