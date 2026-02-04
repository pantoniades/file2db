"""Tests for configuration management."""

import pytest
import os
from pathlib import Path
from file2db.utils.config import ConfigManager, DatabaseConfig, ConfigError


def test_config_manager_loads_config(temp_config_file):
    """Test that ConfigManager loads config file correctly."""
    manager = ConfigManager(config_path=temp_config_file)
    
    assert manager.has_database("test_db")
    assert manager.has_database("test_db_no_password")
    assert manager.has_database("test_db_minimal")
    assert not manager.has_database("nonexistent")


def test_get_database_config(temp_config_file):
    """Test getting database configuration."""
    manager = ConfigManager(config_path=temp_config_file)
    
    config = manager.get_database_config("test_db")
    
    assert config.name == "test_db"
    assert config.host == "localhost"
    assert config.port == 3306
    assert config.user == "testuser"
    assert config.password == "testpass"
    assert config.database == "testdb"


def test_get_database_config_no_password(temp_config_file):
    """Test getting database config without password."""
    manager = ConfigManager(config_path=temp_config_file)
    
    config = manager.get_database_config("test_db_no_password")
    
    assert config.user == "testuser"
    assert config.password is None


def test_get_database_config_minimal(temp_config_file):
    """Test getting minimal database config."""
    manager = ConfigManager(config_path=temp_config_file)
    
    config = manager.get_database_config("test_db_minimal")
    
    assert config.host == "localhost"
    assert config.port == 3306  # Default
    assert config.user is None
    assert config.password is None
    assert config.database is None


def test_get_nonexistent_database(temp_config_file):
    """Test getting nonexistent database raises error."""
    manager = ConfigManager(config_path=temp_config_file)
    
    with pytest.raises(ConfigError) as exc_info:
        manager.get_database_config("nonexistent")
    
    assert "not found" in str(exc_info.value).lower()


def test_list_database_names(temp_config_file):
    """Test listing database names."""
    manager = ConfigManager(config_path=temp_config_file)
    
    names = manager.list_database_names()
    
    assert "test_db" in names
    assert "test_db_no_password" in names
    assert "test_db_minimal" in names


def test_database_config_connection_url():
    """Test generating connection URL."""
    config = DatabaseConfig(
        name="test",
        host="localhost",
        port=3306,
        user="testuser",
        password="testpass",
        database="testdb",
    )
    
    url = config.get_connection_url("mysql")
    
    assert "mysql+mysqlconnector://" in url
    assert "testuser" in url
    assert "testpass" in url
    assert "localhost:3306" in url
    assert "/testdb" in url


def test_database_config_connection_url_no_password():
    """Test generating connection URL without password."""
    config = DatabaseConfig(
        name="test",
        host="localhost",
        port=3306,
        user="testuser",
        database="testdb",
    )
    
    url = config.get_connection_url("mysql")
    
    assert "mysql+mysqlconnector://" in url
    assert "testuser@" in url
    assert "localhost:3306" in url
    assert "/testdb" in url


def test_database_config_connection_url_no_user():
    """Test generating connection URL without user."""
    config = DatabaseConfig(
        name="test",
        host="localhost",
        port=3306,
        database="testdb",
    )
    
    url = config.get_connection_url("mysql")
    
    assert "mysql+mysqlconnector://" in url
    assert "localhost:3306" in url
    assert "/testdb" in url


def test_database_config_connection_url_no_database():
    """Test generating connection URL without database."""
    config = DatabaseConfig(
        name="test",
        host="localhost",
        port=3306,
        user="testuser",
        password="testpass",
    )
    
    url = config.get_connection_url("mysql")
    
    assert "mysql+mysqlconnector://" in url
    assert "testuser" in url
    assert "localhost:3306" in url
    assert url.endswith(":3306") or "/" not in url.split(":3306")[1]


def test_config_find_config_file(tmp_path, monkeypatch):
    """Test finding config file in common locations."""
    # Test local config file
    local_config = tmp_path / "file2db.ini"
    local_config.write_text("[test]\nhost=localhost\n")
    
    original_cwd = os.getcwd()
    try:
        os.chdir(tmp_path)
        manager = ConfigManager()
        assert manager.config_path == local_config
    finally:
        os.chdir(original_cwd)
