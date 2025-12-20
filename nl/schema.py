import pandas as pd
from db.connection import get_engine


def get_database_schema(schema_name: str = "public") -> dict:
    """
    Devuelve el esquema de la base de datos en formato:
    {
        table_name: {
            column_name: data_type,
            ...
        }
    }
    """
    query = f"""
    SELECT
        table_name,
        column_name,
        data_type
    FROM information_schema.columns
    WHERE table_schema = '{schema_name}'
    ORDER BY table_name, ordinal_position;
    """

    engine = get_engine()
    df = pd.read_sql(query, engine)
    
    schema = {}

    for _, row in df.iterrows():
        table = row["table_name"]
        column = row["column_name"]
        dtype = row["data_type"]

        if table not in schema:
            schema[table] = {}

        schema[table][column] = dtype

    return schema
