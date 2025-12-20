import pandas as pd
from db.connection import get_engine

def get_tables():
    query = """
    SELECT table_name
    FROM information_schema.tables
    WHERE table_schema = 'public'
    ORDER BY table_name;
    """
    
    engine = get_engine()
    df = pd.read_sql(query, engine)

    return df["table_name"].tolist()


def get_columns(table_name):
    query = f"""
    SELECT
        column_name,
        data_type
    FROM information_schema.columns
    WHERE table_name = '{table_name}'
    ORDER BY ordinal_position;
    """

    engine = get_engine()
    df = pd.read_sql(query, engine)

    return df