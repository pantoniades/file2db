"""Tests for transformers."""

import pytest
import pandas as pd
from file2db.transformers.column_normalizer import ColumnNormalizer
from file2db.transformers.type_inferrer import TypeInferrer
import sqlalchemy.types as sqltypes


def test_column_normalizer(sample_csv_with_special_chars):
    """Test column name normalization."""
    df = pd.read_csv(sample_csv_with_special_chars)
    
    normalized = ColumnNormalizer.normalize(df)
    
    # Check all columns are lowercase
    assert all(col.islower() for col in normalized.columns)
    
    # Check spaces replaced with underscores
    assert "first_name" in normalized.columns
    assert "lastname" in normalized.columns  # hyphen removed
    
    # Check special characters removed
    assert "emailaddress" in normalized.columns or "email_address" in normalized.columns


def test_column_normalizer_preserves_data(sample_csv_file):
    """Test that normalization doesn't change data."""
    df = pd.read_csv(sample_csv_file)
    original_data = df.copy()
    
    normalized = ColumnNormalizer.normalize(df)
    
    # Data should be the same, only column names changed
    assert len(normalized) == len(original_data)
    assert normalized.values.tolist() == original_data.values.tolist()


def test_type_inferrer_string_types():
    """Test type inference for string columns."""
    df = pd.DataFrame({
        "short": ["a", "b", "c"],
        "long": ["a" * 100] * 3,
    })
    
    types = TypeInferrer.infer_types(df)
    
    assert isinstance(types["short"], sqltypes.NVARCHAR)
    assert isinstance(types["long"], sqltypes.NVARCHAR)
    assert types["long"].length >= 100


def test_type_inferrer_numeric_types():
    """Test type inference for numeric columns."""
    df = pd.DataFrame({
        "integers": [1, 2, 3],
        "floats": [1.5, 2.5, 3.5],
    })
    
    types = TypeInferrer.infer_types(df)
    
    assert isinstance(types["integers"], sqltypes.BIGINT)
    assert isinstance(types["floats"], sqltypes.Float)


def test_type_inferrer_datetime_types():
    """Test type inference for datetime columns."""
    df = pd.DataFrame({
        "dates": pd.date_range("2023-01-01", periods=3),
    })
    
    types = TypeInferrer.infer_types(df)
    
    assert isinstance(types["dates"], sqltypes.DateTime)


def test_type_inferrer_bool_types():
    """Test type inference for boolean columns."""
    df = pd.DataFrame({
        "bools": [True, False, True],
    })
    
    types = TypeInferrer.infer_types(df)
    
    assert isinstance(types["bools"], sqltypes.Boolean)


def test_type_inferrer_unknown_types():
    """Test type inference for unknown types defaults to Text."""
    df = pd.DataFrame({
        "complex": [1+2j, 3+4j],
    })
    
    types = TypeInferrer.infer_types(df)
    
    # Should default to Text for unknown types
    assert isinstance(types["complex"], sqltypes.Text)
