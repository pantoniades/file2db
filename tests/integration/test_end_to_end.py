"""End-to-end integration tests (require database)."""

import pytest
from pathlib import Path
import pandas as pd
from file2db.core import File2DBEngine
from file2db.utils.config import DatabaseConfig, ConfigManager


# Mark all tests in this module as integration tests
pytestmark = pytest.mark.integration


@pytest.fixture
def test_db_config():
    """Get test database configuration."""
    # Try to load from config, or use defaults
    try:
        manager = ConfigManager()
        if manager.has_database("test"):
            return manager.get_database_config("test")
    except Exception:
        pass
    
    # Fallback to default test config
    return DatabaseConfig(
        name="test",
        host="localhost",
        port=3306,
        user="testuser",
        password="testpass",
        database="testdb",
    )


@pytest.mark.skip(reason="Requires actual database connection")
def test_end_to_end_csv_to_mysql(test_db_config, sample_csv_file, tmp_path):
    """Test complete workflow from CSV to MySQL."""
    engine = File2DBEngine(
        db_config=test_db_config,
        normalize_columns=True,
        drop_duplicates=True,
    )
    
    result = engine.process_file(sample_csv_file, table_name="test_integration")
    
    assert result["rows_inserted"] > 0
    assert result["table"] == "test_integration"
    
    # Verify data was inserted (would require actual DB query)
    # This is a placeholder for actual integration test


@pytest.mark.skip(reason="Requires actual database connection")
def test_end_to_end_multiple_files(test_db_config, sample_csv_file, tmp_path):
    """Test processing multiple files."""
    # Create second file
    csv2 = tmp_path / "test2.csv"
    df2 = pd.DataFrame({"X": [1, 2], "Y": [3, 4]})
    df2.to_csv(csv2, index=False)
    
    engine = File2DBEngine(db_config=test_db_config)
    
    result1 = engine.process_file(sample_csv_file, table_name="test1")
    result2 = engine.process_file(csv2, table_name="test2")
    
    assert result1["rows_inserted"] > 0
    assert result2["rows_inserted"] > 0
