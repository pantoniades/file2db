"""Configuration management using .ini files."""

import configparser
import os
from pathlib import Path
from typing import Optional, Dict
from urllib.parse import quote_plus


class ConfigError(Exception):
    """Raised when there's an error with configuration."""

    pass


class DatabaseConfig:
    """Represents a database configuration."""

    def __init__(
        self,
        name: str,
        host: str,
        port: int = 3306,
        user: Optional[str] = None,
        password: Optional[str] = None,
        database: Optional[str] = None,
        schema: Optional[str] = None,
    ):
        self.name = name
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.database = database or schema  # Support both 'database' and 'schema' keys
        self.schema = schema

    def get_connection_url(self, db_type: str = "mysql") -> str:
        """Generate SQLAlchemy connection URL."""
        if db_type.lower() == "mysql":
            user_part = f"{self.user}:{quote_plus(self.password)}@" if self.user and self.password else ""
            if self.user and not self.password:
                user_part = f"{self.user}@"
            db_part = f"/{self.database}" if self.database else ""
            return f"mysql+mysqlconnector://{user_part}{self.host}:{self.port}{db_part}"
        else:
            raise ValueError(f"Unsupported database type: {db_type}")

    def __repr__(self) -> str:
        return (
            f"DatabaseConfig(name={self.name}, host={self.host}, "
            f"port={self.port}, user={self.user}, database={self.database})"
        )


class ConfigManager:
    """Manages database configurations from .ini files."""

    def __init__(self, config_path: Optional[Path] = None):
        """
        Initialize ConfigManager.

        Args:
            config_path: Path to .ini config file. If None, looks for
                        file2db.ini in current directory and ~/.file2db.ini
        """
        self.config_path = config_path or self._find_config_file()
        self.config = configparser.ConfigParser()
        if self.config_path and self.config_path.exists():
            self.config.read(self.config_path)

    @staticmethod
    def _find_config_file() -> Optional[Path]:
        """Find config file in common locations."""
        # Check current directory
        local_config = Path("file2db.ini")
        if local_config.exists():
            return local_config

        # Check home directory
        home_config = Path.home() / ".file2db.ini"
        if home_config.exists():
            return home_config

        return None

    def get_database_config(self, name: str) -> DatabaseConfig:
        """
        Get database configuration by name.

        Args:
            name: Name of the database configuration section

        Returns:
            DatabaseConfig object

        Raises:
            ConfigError: If configuration not found or invalid
        """
        if not self.config.has_section(name):
            raise ConfigError(
                f"Database configuration '{name}' not found. "
                f"Available configurations: {self.list_database_names()}"
            )

        section = self.config[name]

        # Get values with defaults
        host = section.get("host")
        if not host:
            raise ConfigError(f"Database '{name}' missing required 'host' field")

        port = section.getint("port", fallback=3306)
        user = section.get("user", fallback=None)
        password = section.get("password", fallback=None)
        database = section.get("database", fallback=None) or section.get("schema", fallback=None)

        # Support environment variable expansion
        if password and password.startswith("${") and password.endswith("}"):
            env_var = password[2:-1]
            password = os.getenv(env_var, password)

        return DatabaseConfig(
            name=name,
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            schema=database,
        )

    def list_database_names(self) -> list[str]:
        """List all available database configuration names."""
        return [section for section in self.config.sections() if section != "DEFAULT"]

    def has_database(self, name: str) -> bool:
        """Check if a database configuration exists."""
        return self.config.has_section(name)
