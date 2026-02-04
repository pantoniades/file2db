"""Core engine that orchestrates file reading, transformation, and database insertion."""

from pathlib import Path
from typing import Optional
import pandas as pd
from file2db.readers.csv_reader import CSVReader
from file2db.connectors.mysql import MySQLConnector
from file2db.transformers.column_normalizer import ColumnNormalizer
from file2db.transformers.type_inferrer import TypeInferrer
from file2db.utils.config import DatabaseConfig, ConfigError


class File2DBEngine:
    """Main engine for processing files and inserting into databases."""

    def __init__(
        self,
        db_config: DatabaseConfig,
        normalize_columns: bool = True,
        drop_duplicates: bool = True,
        chunk_size: int = 1000,
        if_exists: str = "append",
    ):
        """
        Initialize File2DB engine.

        Args:
            db_config: Database configuration
            normalize_columns: Whether to normalize column names
            drop_duplicates: Whether to drop duplicate rows
            chunk_size: Number of rows per insert chunk
            if_exists: What to do if table exists ('fail', 'replace', 'append')
        """
        self.db_config = db_config
        self.normalize_columns = normalize_columns
        self.drop_duplicates = drop_duplicates
        self.chunk_size = chunk_size
        self.if_exists = if_exists

        # Initialize components
        self.reader = CSVReader()
        self.connector = MySQLConnector()
        self.column_normalizer = ColumnNormalizer()
        self.type_inferrer = TypeInferrer()

    def process_file(
        self, file_path: Path, table_name: Optional[str] = None
    ) -> dict:
        """
        Process a single file and insert into database.

        Args:
            file_path: Path to the file to process
            table_name: Name for the database table (defaults to file stem)

        Returns:
            Dictionary with processing results
        """
        # Determine table name
        if table_name is None:
            table_name = file_path.stem

        # Read file
        df = self.reader.read(file_path)

        original_row_count = len(df)

        # Normalize columns if requested
        if self.normalize_columns:
            df = self.column_normalizer.normalize(df)

        # Drop duplicates if requested
        if self.drop_duplicates:
            df = df.drop_duplicates(keep="last", ignore_index=True)

        final_row_count = len(df)

        # Infer SQL types
        sql_types = self.type_inferrer.infer_types(df)

        # Connect to database
        connection_url = self.db_config.get_connection_url("mysql")
        self.connector.connect(connection_url)

        try:
            # Insert data
            rows_inserted = self.connector.insert_data(
                df=df,
                table_name=table_name,
                if_exists=self.if_exists,
                chunk_size=self.chunk_size,
                dtype=sql_types,
            )

            return {
                "file": str(file_path),
                "table": table_name,
                "original_rows": original_row_count,
                "final_rows": final_row_count,
                "rows_inserted": rows_inserted,
                "columns": len(df.columns),
                "duplicates_dropped": original_row_count - final_row_count,
            }
        finally:
            self.connector.close()
