import pandas as pd
import os
from datetime import datetime, timezone

LOG_FILE = "logs/nl2sql_log.csv"

def log_interaction(
    question: str,
    sql: str,
    status: str,
    errors: list,
    model: str
):
    os.makedirs("logs", exist_ok=True)

    new_row = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "question": question,
        "sql": sql,
        "status": status,
        "errors": "; ".join(errors) if errors else "",
        "model": model
    }

    df_new = pd.DataFrame([new_row])

    if os.path.isfile(LOG_FILE):
        df_existing = pd.read_csv(LOG_FILE)
        df = pd.concat([df_existing, df_new], ignore_index=True)
    else:
        df = df_new

    df.to_csv(LOG_FILE, index=False)
