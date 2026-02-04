#! /usr/bin/env python

import pandas as pd
import numpy as np
import argparse
import pathlib
import sqlalchemy
from datetime import datetime



def get_mysql_engine(env: str):
    """Create a SQLAlchemy Engine for the appropriate database

    Args:
        env (str): Should be one of 'dev', 'prod', or 'local'

    Returns:
        Engine : Connection to the OCI environement or local MySQL Server
    """
    environments = {
        'dev': 'mysql+mysqlconnector://mds_dev:MDSer4life!@10.0.0.27:3306/oci_metrics_dev',
        'prod': 'mysql+mysqlconnector://mds_dev:MDSer4life!@10.0.0.250:3306/se_oci_metrics',
        'local': 'mysql+mysqlconnector://mds_dev:MDSer4life!@localhost/oci_metrics'
    }

    #connect_string = environments[env]
    connect_string = 'mysql+mysqlconnector://reviewer:M00v33_review!@localhost/movies' 

    engine = sqlalchemy.create_engine(connect_string, echo=True)

    return engine

def sql_types( dfparam: pd.DataFrame ) -> dict:
        dtypedict = {}
        for i, j in zip(dfparam.columns, dfparam.dtypes):
            match str(j):
                case "str":
                    max_length = 32
                    try:
                        max_length = int(dfparam[i].str.len().max())
                        if (max_length > 99):
                            max_length *= 2
                        else:
                            max_length += 32
                    except Exception as e:
                        print(
                            f"Error: couldn't get SQL type of column {i}: {e}")
                    dtypedict.update(
                        {i: sqlalchemy.types.NVARCHAR(length=max_length)})
                case "datetime":
                    dtypedict.update({i: sqlalchemy.types.DateTime()})
                case "float64":
                    dtypedict.update(
                        {i: sqlalchemy.types.Float(precision=3, asdecimal=True)})
                case "int64":
                    dtypedict.update({i: sqlalchemy.types.BIGINT()})
                case _:  # the ELSE case
                    print( f"Found column {i} of type {str(j)}")
                    continue

        return dtypedict


def load_csv(filename: str, prod: bool, tablename: str = None, normalize: bool = True):
    df = pd.read_csv(filename)
    env = None
    if (prod):
        env = 'prod'
    else:
        env = 'local'
    engine = get_mysql_engine(env)
    if (tablename is not None):
        name = tablename
    else:
        name = filename.stem

    if (normalize):
        df = normalize_column_names(df)
       
    sqltypes = sql_types( df )

    print( f"Ready to create table with types: {sqltypes}" )
    
    df = df.drop_duplicates( keep="last", ignore_index=True )

    #for v in np.array_split(df, 5):
    #    v.to_sql(name, engine, if_exists='append', chunksize=500, index=False, dtype=sqltypes )
    df.to_sql( name, engine, if_exists='append', chunksize=1000, index=False, dtype=sqltypes )

    print(
        f"Loaded file {filename} into table {name} with {len(df.index)} rows")
    return 1


def normalize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    Takes a dataframe and converts all column names into all lowercase, spaces to underscores and no special characters
    """
    df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
    df.columns = df.columns.str.strip().str.lower().str.replace('-', '')
    df.columns = df.columns.str.replace(r'[^\w\s]+', '')
    return df


def main():
    parser = argparse.ArgumentParser(
        description="A file to load CSV files into heatwave")
    parser.add_argument('filenames', metavar='file', type=pathlib.Path, nargs='+',
                        help='a comma-separated file to be loaded into MySQL')
    parser.add_argument('-P', '--production', action='store_true',
                        help='Set to use Production rather than Dev database')
    parser.add_argument(
        '-t', '--table', help='Name for the db table. Default is file name stem')
    parser.add_argument(
        '--normal', help='Normalize column names (lowercase, spaces to underscores)', action='store_false')
    args = parser.parse_args()

    for f in args.filenames:
        load_csv(f, args.production, args.table, args.normal)

    print(f"Completed at {datetime.now()}")


# if we're invoked, run main()
if __name__ == "__main__":
    print(f"Starting run at {datetime.now()}")
    main()
