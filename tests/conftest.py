"""Pytest configuration and fixtures."""

import pytest
import tempfile
import configparser
from pathlib import Path
import pandas as pd
from file2db.utils.config import DatabaseConfig


@pytest.fixture
def temp_config_file(tmp_path):
    """Create a temporary config file."""
    config_path = tmp_path / "file2db.ini"
    config = configparser.ConfigParser()
    
    config["test_db"] = {
        "host": "localhost",
        "port": "3306",
        "user": "testuser",
        "password": "testpass",
        "database": "testdb",
    }
    
    config["test_db_no_password"] = {
        "host": "localhost",
        "port": "3306",
        "user": "testuser",
        "database": "testdb",
    }
    
    config["test_db_minimal"] = {
        "host": "localhost",
    }
    
    with open(config_path, "w") as f:
        config.write(f)
    
    return config_path


@pytest.fixture
def sample_csv_file(tmp_path):
    """Create a sample CSV file for testing."""
    csv_path = tmp_path / "test.csv"
    df = pd.DataFrame({
        "Name": ["Alice", "Bob", "Charlie"],
        "Age": [25, 30, 35],
        "Salary": [50000.50, 60000.75, 70000.00],
        "Active": [True, False, True],
    })
    df.to_csv(csv_path, index=False)
    return csv_path


@pytest.fixture
def sample_csv_with_duplicates(tmp_path):
    """Create a CSV file with duplicate rows."""
    csv_path = tmp_path / "duplicates.csv"
    df = pd.DataFrame({
        "ID": [1, 2, 2, 3, 3],
        "Name": ["Alice", "Bob", "Bob", "Charlie", "Charlie"],
        "Value": [10, 20, 20, 30, 30],
    })
    df.to_csv(csv_path, index=False)
    return csv_path


@pytest.fixture
def sample_csv_with_special_chars(tmp_path):
    """Create a CSV file with special characters in column names."""
    csv_path = tmp_path / "special.csv"
    df = pd.DataFrame({
        "First Name": ["Alice", "Bob"],
        "Last-Name": ["Smith", "Jones"],
        "Email@Address": ["alice@test.com", "bob@test.com"],
        "Age (Years)": [25, 30],
    })
    df.to_csv(csv_path, index=False)
    return csv_path
