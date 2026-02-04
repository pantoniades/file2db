"""SQL type inference from pandas DataFrames."""

from typing import Dict
import pandas as pd
import sqlalchemy.types as sqltypes


class TypeInferrer:
    """Infers SQL column types from pandas DataFrame dtypes."""

    @staticmethod
    def infer_types(df: pd.DataFrame) -> Dict[str, sqltypes.TypeEngine]:
        """
        Infer SQL column types from DataFrame dtypes.

        Args:
            df: DataFrame to infer types from

        Returns:
            Dictionary mapping column names to SQLAlchemy types
        """
        dtypedict: Dict[str, sqltypes.TypeEngine] = {}

        for column_name, dtype in zip(df.columns, df.dtypes):
            dtype_str = str(dtype)

            match dtype_str:
                case "object" | "string":
                    # Infer VARCHAR length from data
                    max_length = 32
                    try:
                        max_length = int(df[column_name].astype(str).str.len().max())
                        if max_length > 99:
                            max_length *= 2
                        else:
                            max_length += 32
                    except Exception:
                        # If we can't determine, use a safe default
                        max_length = 255
                    dtypedict[column_name] = sqltypes.NVARCHAR(length=max_length)

                case "datetime64[ns]" | "datetime64":
                    dtypedict[column_name] = sqltypes.DateTime()

                case "float64" | "float32":
                    dtypedict[column_name] = sqltypes.Float(precision=3, asdecimal=True)

                case "int64" | "int32":
                    dtypedict[column_name] = sqltypes.BIGINT()

                case "bool":
                    dtypedict[column_name] = sqltypes.Boolean()

                case _:
                    # Default to TEXT for unknown types
                    dtypedict[column_name] = sqltypes.Text()

        return dtypedict
