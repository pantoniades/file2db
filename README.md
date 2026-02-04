# File2DB

A modular, test-driven utility to push CSV files into MySQL databases with a beautiful color-coded CLI and progress indicators.

## Features

- ✅ **CSV to MySQL** - Push CSV files into MySQL databases
- ✅ **Named Database Configurations** - Save database connections in `.ini` files
- ✅ **Color-Coded CLI** - Beautiful terminal output with progress bars
- ✅ **Modular Architecture** - Easy to extend with new file types and databases
- ✅ **Comprehensive Tests** - Full test suite with unit and integration tests
- ✅ **Column Normalization** - Automatic column name cleaning
- ✅ **Type Inference** - Automatic SQL type detection from data
- ✅ **Duplicate Handling** - Optional duplicate row removal

## Installation

### From Source

```bash
git clone <repository-url>
cd file2db
pip install -e .
```

### Development Installation

```bash
pip install -e ".[dev]"
```

## Quick Start

1. **Create a configuration file** (`file2db.ini`):

```ini
[local]
host = localhost
port = 3306
user = myuser
password = mypass
database = mydb
```

2. **Run file2db**:

```bash
file2db data.csv --db local
```

## Configuration

The configuration file (`file2db.ini`) can be placed in:
- Current directory: `./file2db.ini`
- Home directory: `~/.file2db.ini`

Or specify a custom path with `--config /path/to/config.ini`

### Configuration Format

Each section defines a named database configuration:

```ini
[my_database]
host = localhost          # Required
port = 3306              # Optional, defaults to 3306
user = myuser            # Optional
password = mypass        # Optional, can use ${ENV_VAR} for env vars
database = mydb          # Optional (can also use 'schema')
```

### Multiple Configurations

You can define multiple database configurations:

```ini
[local]
host = localhost
user = dev_user
password = dev_pass
database = dev_db

[production]
host = prod.example.com
user = prod_user
password = ${PROD_PASSWORD}
database = prod_db
```

## Usage

### Basic Usage

```bash
# Single file
file2db data.csv --db local

# Multiple files
file2db file1.csv file2.csv file3.csv --db local

# Specify table name
file2db data.csv --db local --table my_table
```

### Options

```
Options:
  --db, -d TEXT          Name of database configuration (required)
  --table, -t TEXT       Table name (defaults to file name stem)
  --config, -c PATH      Path to config file
  --no-normalize         Don't normalize column names
  --no-dedup             Don't drop duplicate rows
  --chunk-size INTEGER   Rows per insert chunk (default: 1000)
  --if-exists TEXT       What to do if table exists: fail/replace/append (default: append)
  --verbose, -v          Verbose output
  --help                 Show this message
```

### Examples

```bash
# Append to existing table
file2db data.csv --db local --if-exists append

# Replace existing table
file2db data.csv --db local --if-exists replace

# Don't normalize column names
file2db data.csv --db local --no-normalize

# Large file with custom chunk size
file2db large.csv --db local --chunk-size 5000

# Verbose output
file2db data.csv --db local --verbose
```

## Architecture

File2DB is built with a modular architecture for easy extension:

```
file2db/
├── readers/          # File format readers (CSV, JSON, Excel, etc.)
├── connectors/       # Database connectors (MySQL, PostgreSQL, etc.)
├── transformers/     # Data transformers (normalization, type inference)
├── utils/            # Utilities (config management)
└── core.py           # Main engine orchestrating the workflow
```

### Adding New File Types

1. Create a new reader class inheriting from `BaseReader`
2. Implement `read()` and `can_read()` methods
3. Register in `readers/__init__.py`

### Adding New Databases

1. Create a new connector class inheriting from `BaseConnector`
2. Implement `connect()`, `insert_data()`, and `close()` methods
3. Register in `connectors/__init__.py`

## Testing

Run the test suite:

```bash
# All tests
pytest

# With coverage
pytest --cov=file2db --cov-report=html

# Unit tests only
pytest tests/unit

# Integration tests (require database)
pytest tests/integration -m integration
```

## Development

### Code Formatting

```bash
black file2db tests
```

### Type Checking

```bash
mypy file2db
```

### Linting

```bash
flake8 file2db tests
```

## Requirements

- Python 3.10+
- pandas >= 2.0.0
- SQLAlchemy >= 2.0.0
- mysql-connector-python >= 8.0.0
- click >= 8.0.0
- rich >= 13.0.0

## License

MIT

## Version History

### 1.0.0 (Current)
- Initial release
- CSV to MySQL support
- Named database configurations via .ini files
- Color-coded CLI with progress indicators
- Comprehensive test suite
- Modular architecture for future expansion
