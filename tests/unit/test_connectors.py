"""Tests for database connectors."""

import pytest
from unittest.mock import Mock, patch, MagicMock
import pandas as pd
from file2db.connectors.mysql import MySQLConnector
from file2db.utils.config import DatabaseConfig


def test_mysql_connector_initialization():
    """Test MySQL connector initialization."""
    connector = MySQLConnector()
    
    assert connector.engine is None


def test_mysql_connector_connect():
    """Test MySQL connector connection."""
    connector = MySQLConnector()
    
    config = DatabaseConfig(
        name="test",
        host="localhost",
        port=3306,
        user="testuser",
        password="testpass",
        database="testdb",
    )
    
    connection_url = config.get_connection_url("mysql")
    connector.connect(connection_url)
    
    assert connector.engine is not None


def test_mysql_connector_insert_data_without_connection():
    """Test that insert_data raises error if not connected."""
    connector = MySQLConnector()
    df = pd.DataFrame({"col1": [1, 2, 3]})
    
    with pytest.raises(RuntimeError, match="Not connected"):
        connector.insert_data(df, "test_table")


@patch("file2db.connectors.mysql.sqlalchemy.create_engine")
@patch("pandas.DataFrame.to_sql")
def test_mysql_connector_insert_data(mock_to_sql, mock_create_engine):
    """Test MySQL connector data insertion."""
    # Mock engine
    mock_engine = MagicMock()
    mock_create_engine.return_value = mock_engine
    
    connector = MySQLConnector()
    connector.connect("mysql+mysqlconnector://test")
    
    df = pd.DataFrame({"col1": [1, 2, 3], "col2": ["a", "b", "c"]})
    
    result = connector.insert_data(df, "test_table", if_exists="append", chunk_size=100)
    
    assert result == 3
    # Verify to_sql was called with correct parameters
    mock_to_sql.assert_called_once_with(
        "test_table",
        mock_engine,
        if_exists="append",
        chunksize=100,
        index=False,
        dtype=None,
    )


def test_mysql_connector_close():
    """Test MySQL connector closes connection."""
    connector = MySQLConnector()
    
    config = DatabaseConfig(
        name="test",
        host="localhost",
        port=3306,
        user="testuser",
        password="testpass",
        database="testdb",
    )
    
    connection_url = config.get_connection_url("mysql")
    connector.connect(connection_url)
    
    assert connector.engine is not None
    
    connector.close()
    
    assert connector.engine is None


def test_mysql_connector_context_manager():
    """Test MySQL connector as context manager."""
    connector = MySQLConnector()
    
    config = DatabaseConfig(
        name="test",
        host="localhost",
        port=3306,
        user="testuser",
        password="testpass",
        database="testdb",
    )
    
    connection_url = config.get_connection_url("mysql")
    
    with connector:
        connector.connect(connection_url)
        assert connector.engine is not None
    
    # Should be closed after context
    assert connector.engine is None
