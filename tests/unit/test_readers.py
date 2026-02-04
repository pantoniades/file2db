"""Tests for file readers."""

import pytest
from pathlib import Path
import pandas as pd
from file2db.readers.csv_reader import CSVReader


def test_csv_reader_can_read_csv(sample_csv_file):
    """Test CSV reader can identify CSV files."""
    reader = CSVReader()
    
    assert reader.can_read(sample_csv_file)
    assert not reader.can_read(Path("test.txt"))
    assert not reader.can_read(Path("test.json"))


def test_csv_reader_reads_csv(sample_csv_file):
    """Test CSV reader reads CSV files correctly."""
    reader = CSVReader()
    
    df = reader.read(sample_csv_file)
    
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 3
    assert list(df.columns) == ["Name", "Age", "Salary", "Active"]
    assert df["Name"].iloc[0] == "Alice"


def test_csv_reader_with_kwargs(sample_csv_file):
    """Test CSV reader passes kwargs to pandas."""
    reader = CSVReader()
    
    # Test with skiprows
    df = reader.read(sample_csv_file, skiprows=1)
    
    assert len(df) == 2  # Should skip first row
