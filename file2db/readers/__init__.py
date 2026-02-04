"""File readers for different file formats."""

from file2db.readers.base import BaseReader
from file2db.readers.csv_reader import CSVReader

__all__ = ["BaseReader", "CSVReader"]
