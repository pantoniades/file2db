# File2DB Refactoring Plan

## Current State Analysis

### Existing `csv2mysql.py` Features
- ✅ Reads CSV files using pandas
- ✅ Connects to MySQL via SQLAlchemy
- ✅ Infers SQL column types from pandas dtypes
- ✅ Normalizes column names (lowercase, underscores)
- ✅ Supports multiple files
- ✅ CLI interface with argparse
- ✅ Handles duplicates

### Issues & Limitations
- ❌ Hardcoded database credentials (security risk)
- ❌ No tests
- ❌ Limited error handling
- ❌ Type inference is basic (only handles str, datetime, float64, int64)
- ❌ No validation of data before insertion
- ❌ No support for different file formats (only CSV)
- ❌ No support for different databases (only MySQL)
- ❌ No configuration file support
- ❌ No logging (only print statements)
- ❌ No dry-run mode
- ❌ Limited CLI options
- ❌ No progress indicators for large files
- ❌ No transaction management/rollback on errors

## Goals

### Phase 1: Foundation (Test-Driven Refactoring)
1. **Test Coverage**: Add comprehensive unit and integration tests
2. **Code Organization**: Refactor into modular components
3. **Error Handling**: Robust error handling and validation
4. **Security**: Remove hardcoded credentials, use environment variables/config files
5. **Logging**: Replace print statements with proper logging

### Phase 2: Generalization
1. **Multiple File Formats**: Support CSV, JSON, Parquet, Excel
2. **Multiple Databases**: Support MySQL, PostgreSQL, SQLite
3. **Configuration**: YAML/TOML config file support
4. **Schema Management**: Better type inference, custom type mappings
5. **Data Validation**: Pre-insert validation, schema validation

### Phase 3: Enhanced Features
1. **CLI Improvements**: Better UX, progress bars, dry-run mode
2. **Performance**: Streaming for large files, batch optimization
3. **Monitoring**: Better progress tracking, statistics
4. **Documentation**: Comprehensive docs and examples

## Proposed Architecture

### Project Structure
```
file2db/
├── file2db/
│   ├── __init__.py
│   ├── cli.py              # CLI entry point
│   ├── config.py           # Configuration management
│   ├── connectors/
│   │   ├── __init__.py
│   │   ├── base.py         # Abstract base connector
│   │   ├── mysql.py        # MySQL connector
│   │   └── postgresql.py   # PostgreSQL connector (future)
│   ├── readers/
│   │   ├── __init__.py
│   │   ├── base.py         # Abstract base reader
│   │   ├── csv_reader.py   # CSV reader
│   │   ├── json_reader.py  # JSON reader (future)
│   │   └── excel_reader.py # Excel reader (future)
│   ├── transformers/
│   │   ├── __init__.py
│   │   ├── column_normalizer.py
│   │   └── type_inferrer.py
│   ├── validators/
│   │   ├── __init__.py
│   │   └── data_validator.py
│   └── utils/
│       ├── __init__.py
│       └── logger.py
├── tests/
│   ├── __init__.py
│   ├── unit/
│   │   ├── test_readers.py
│   │   ├── test_connectors.py
│   │   ├── test_transformers.py
│   │   └── test_validators.py
│   ├── integration/
│   │   ├── test_csv_to_mysql.py
│   │   └── fixtures/
│   └── conftest.py
├── docs/
│   ├── README.md
│   ├── CONFIGURATION.md
│   └── EXAMPLES.md
├── pyproject.toml          # Modern Python project config
├── requirements.txt        # Dependencies
├── requirements-dev.txt    # Dev dependencies
├── .env.example            # Example environment variables
└── file2db.yaml.example    # Example config file
```

### Core Components

#### 1. Readers (`readers/`)
- Abstract base class for file readers
- Implementations: CSVReader, JSONReader, ExcelReader, ParquetReader
- Returns standardized data format (DataFrame or iterator)

#### 2. Connectors (`connectors/`)
- Abstract base class for database connectors
- Implementations: MySQLConnector, PostgreSQLConnector, SQLiteConnector
- Handles connection, schema creation, data insertion

#### 3. Transformers (`transformers/`)
- Column name normalization
- Type inference and mapping
- Data cleaning/transformation

#### 4. Validators (`validators/`)
- Schema validation
- Data validation before insertion
- Constraint checking

#### 5. Configuration (`config.py`)
- Environment variable support
- Config file support (YAML/TOML)
- Credential management (no hardcoding)

#### 6. CLI (`cli.py`)
- Modern CLI using `click` or `typer`
- Progress bars
- Dry-run mode
- Verbose logging
- Better error messages

## Implementation Phases

### Phase 1: Foundation & Testing (Week 1-2)
1. **Setup Project Structure**
   - Create package structure
   - Setup pytest, black, mypy, flake8
   - Create pyproject.toml

2. **Refactor Core Components**
   - Extract readers into separate module
   - Extract connectors into separate module
   - Extract transformers into separate module
   - Add proper error handling

3. **Add Tests**
   - Unit tests for each component
   - Integration tests with test database
   - Fixtures for test data

4. **Security Improvements**
   - Remove hardcoded credentials
   - Add environment variable support
   - Add config file support

5. **Logging**
   - Replace print with logging
   - Configurable log levels

### Phase 2: Generalization (Week 3-4)
1. **Multiple File Formats**
   - Add JSON reader
   - Add Excel reader
   - Add Parquet reader
   - Unified interface

2. **Multiple Databases**
   - Add PostgreSQL support
   - Add SQLite support
   - Abstract database-specific logic

3. **Better Type Inference**
   - Improved type detection
   - Custom type mappings
   - Configurable type rules

### Phase 3: Enhanced Features (Week 5+)
1. **CLI Improvements**
   - Progress bars (tqdm)
   - Dry-run mode
   - Better error messages
   - Interactive mode

2. **Performance**
   - Streaming for large files
   - Batch size optimization
   - Parallel processing option

3. **Documentation**
   - Comprehensive README
   - Configuration guide
   - Examples

## Technology Stack

### Core Dependencies
- `pandas` - Data manipulation
- `sqlalchemy` - Database abstraction
- `pymysql` or `mysql-connector-python` - MySQL driver
- `pyyaml` or `toml` - Config file parsing
- `python-dotenv` - Environment variable management

### Development Dependencies
- `pytest` - Testing framework
- `pytest-cov` - Coverage reporting
- `black` - Code formatting
- `mypy` - Type checking
- `flake8` - Linting
- `click` or `typer` - Modern CLI framework

### Optional Dependencies
- `openpyxl` - Excel support
- `pyarrow` - Parquet support
- `psycopg2` - PostgreSQL support
- `tqdm` - Progress bars

## Testing Strategy

### Unit Tests
- Test each component in isolation
- Mock external dependencies (database, file system)
- Test edge cases and error conditions

### Integration Tests
- Test with real database (test container or local test DB)
- Test end-to-end workflows
- Test with sample CSV files

### Test Coverage Goals
- Aim for 80%+ code coverage
- Critical paths should have 100% coverage

## Configuration Approach

### Environment Variables
```bash
FILE2DB_DB_HOST=localhost
FILE2DB_DB_PORT=3306
FILE2DB_DB_USER=reviewer
FILE2DB_DB_PASSWORD=password
FILE2DB_DB_NAME=movies
FILE2DB_DB_TYPE=mysql
```

### Config File (YAML)
```yaml
database:
  type: mysql
  host: localhost
  port: 3306
  user: reviewer
  password: ${DB_PASSWORD}  # Can reference env vars
  database: movies

defaults:
  normalize_columns: true
  drop_duplicates: true
  chunk_size: 1000
  if_exists: append
```

## CLI Design

### Proposed CLI Interface
```bash
# Basic usage
file2db data.csv

# Specify table name
file2db data.csv --table my_table

# Multiple files
file2db file1.csv file2.csv file3.csv

# Different database
file2db data.csv --db-type postgresql --db-name mydb

# Dry run
file2db data.csv --dry-run

# Verbose output
file2db data.csv --verbose

# Use config file
file2db data.csv --config config.yaml

# Custom options
file2db data.csv --chunk-size 5000 --if-exists replace
```

## Migration Path

1. **Keep existing script working** - Don't break current functionality
2. **Gradual migration** - Refactor piece by piece
3. **Backward compatibility** - Support existing CLI arguments initially
4. **Documentation** - Update docs as we go

## Next Steps

1. Review and approve this plan
2. Set up project structure
3. Create initial test suite
4. Begin Phase 1 implementation
