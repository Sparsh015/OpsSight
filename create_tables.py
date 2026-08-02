from sqlalchemy import inspect, text

from app.database import Base, engine
from models import *

Base.metadata.create_all(bind=engine)

MONITOR_COLUMNS = {
    "headers": "JSON",
    "query_params": "JSON",
    "request_body": "JSON",
    "timeout": "INTEGER DEFAULT 10",
    "expected_status_code": "INTEGER DEFAULT 200",
    "expected_response": "JSON",
}

insp = inspect(engine)
existing_columns = {col["name"] for col in insp.get_columns("monitors")}

with engine.begin() as conn:
    for column_name, column_type in MONITOR_COLUMNS.items():
        if column_name not in existing_columns:
            conn.execute(
                text(f"ALTER TABLE monitors ADD COLUMN {column_name} {column_type}")
            )
            print(f"Added column monitors.{column_name}")

print("Tables created successfully")
