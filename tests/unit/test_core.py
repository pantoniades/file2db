"""Tests for core engine."""

import pytest
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
import pandas as pd
from file2db.core import File2DBEngine
from file2db.utils.config import DatabaseConfig


@pytest.fixture
def mock_db_config():
    """Create a mock database config."""
    return DatabaseConfig(
        name="test",
        host="localhost",
        port=3306,
        user="testuser",
        password="testpass",
        database="testdb",
    )


@patch("file2db.core.MySQLConnector")
def test_file2db_engine_process_file(mock_connector_class, mock_db_config, sample_csv_file):
    """Test processing a file."""
    # Mock connector
    mock_connector = MagicMock()
    mock_connector_class.return_value = mock_connector
    
    engine = File2DBEngine(
        db_config=mock_db_config,
        normalize_columns=True,
        drop_duplicates=True,
    )
    
    result = engine.process_file(sample_csv_file, table_name="test_table")
    
    assert result["file"] == str(sample_csv_file)
    assert result["table"] == "test_table"
    assert result["rows_inserted"] == 3
    assert result["columns"] == 4
    
    # Verify connector was used
    mock_connector.connect.assert_called_once()
    mock_connector.insert_data.assert_called_once()
    mock_connector.close.assert_called_once()


@patch("file2db.core.MySQLConnector")
def test_file2db_engine_no_normalize(mock_connector_class, mock_db_config, sample_csv_file):
    """Test processing without column normalization."""
    mock_connector = MagicMock()
    mock_connector_class.return_value = mock_connector
    
    engine = File2DBEngine(
        db_config=mock_db_config,
        normalize_columns=False,
        drop_duplicates=False,
    )
    
    result = engine.process_file(sample_csv_file)
    
    # Table name should be file stem
    assert result["table"] == "test"
    
    # Verify no normalization happened (check via mock calls)
    mock_connector.insert_data.assert_called_once()


@patch("file2db.core.MySQLConnector")
def test_file2db_engine_drop_duplicates(mock_connector_class, mock_db_config, sample_csv_with_duplicates):
    """Test dropping duplicates."""
    mock_connector = MagicMock()
    mock_connector_class.return_value = mock_connector
    
    engine = File2DBEngine(
        db_config=mock_db_config,
        normalize_columns=False,
        drop_duplicates=True,
    )
    
    result = engine.process_file(sample_csv_with_duplicates)
    
    assert result["original_rows"] == 5
    assert result["final_rows"] == 3  # After dropping duplicates
    assert result["duplicates_dropped"] == 2


@patch("file2db.core.MySQLConnector")
def test_file2db_engine_no_dedup(mock_connector_class, mock_db_config, sample_csv_with_duplicates):
    """Test without dropping duplicates."""
    mock_connector = MagicMock()
    mock_connector_class.return_value = mock_connector
    
    engine = File2DBEngine(
        db_config=mock_db_config,
        normalize_columns=False,
        drop_duplicates=False,
    )
    
    result = engine.process_file(sample_csv_with_duplicates)
    
    assert result["original_rows"] == 5
    assert result["final_rows"] == 5  # No duplicates dropped
    assert result["duplicates_dropped"] == 0


@patch("file2db.core.MySQLConnector")
def test_file2db_engine_chunk_size(mock_connector_class, mock_db_config, sample_csv_file):
    """Test custom chunk size."""
    mock_connector = MagicMock()
    mock_connector_class.return_value = mock_connector
    
    engine = File2DBEngine(
        db_config=mock_db_config,
        chunk_size=500,
    )
    
    engine.process_file(sample_csv_file)
    
    # Check that insert_data was called with correct chunk_size
    call_args = mock_connector.insert_data.call_args
    assert call_args[1]["chunk_size"] == 500


@patch("file2db.core.MySQLConnector")
def test_file2db_engine_if_exists(mock_connector_class, mock_db_config, sample_csv_file):
    """Test if_exists parameter."""
    mock_connector = MagicMock()
    mock_connector_class.return_value = mock_connector
    
    engine = File2DBEngine(
        db_config=mock_db_config,
        if_exists="replace",
    )
    
    engine.process_file(sample_csv_file)
    
    # Check that insert_data was called with correct if_exists
    call_args = mock_connector.insert_data.call_args
    assert call_args[1]["if_exists"] == "replace"
