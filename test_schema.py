from nl.schema import get_database_schema

schema = get_database_schema()

for table, columns in schema.items():
    print(f"\n📦 {table}")
    for col, dtype in columns.items():
        print(f"  - {col}: {dtype}")
