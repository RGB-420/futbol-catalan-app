import pandas as pd
from db.connection import get_connection

def run_query(query: str):
    conn = get_connection()
    try:
        df = pd.read_sql(query, conn)
        return df, None
    except Exception as e:
        return None, str(e)
    finally:
        conn.close()
