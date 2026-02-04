# Quick Start Guide

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Or install in development mode
pip install -e ".[dev]"
```

## Setup

1. **Create a configuration file** (`file2db.ini`):

```ini
[local]
host = localhost
port = 3306
user = reviewer
password = M00v33_review!
database = movies
```

2. **Place the config file** in one of these locations:
   - Current directory: `./file2db.ini`
   - Home directory: `~/.file2db.ini`
   - Or specify with `--config /path/to/file2db.ini`

## Usage

```bash
# Basic usage
file2db data.csv --db local

# Multiple files
file2db file1.csv file2.csv --db local

# Custom table name
file2db data.csv --db local --table my_table

# Verbose output
file2db data.csv --db local --verbose

# Replace existing table
file2db data.csv --db local --if-exists replace
```

## Running Tests

```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Run all tests
pytest

# Run with coverage
pytest --cov=file2db --cov-report=html

# Run specific test file
pytest tests/unit/test_config.py
```

## Project Structure

```
file2db/
├── file2db/              # Main package
│   ├── readers/         # File format readers
│   ├── connectors/      # Database connectors
│   ├── transformers/    # Data transformers
│   ├── utils/           # Utilities (config)
│   ├── core.py          # Main engine
│   └── cli.py           # CLI interface
├── tests/               # Test suite
│   ├── unit/           # Unit tests
│   └── integration/    # Integration tests
├── file2db.ini.example # Example config
└── README.md           # Full documentation
```

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [file2db.ini.example](file2db.ini.example) for configuration examples
- Review [VERSION_1.0_FEATURES.md](VERSION_1.0_FEATURES.md) for feature list
