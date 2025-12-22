import re

import sqlparse
from sqlparse.sql import IdentifierList, Identifier, Comparison, Function, Parenthesis
from sqlparse.tokens import Keyword, DML

from nl.schema import get_database_schema
from nl.relations import get_relations

AGGREGATE_FUNCTIONS = {"COUNT", "SUM", "AVG", "MIN", "MAX"}

def contains_case_when(sql: str) -> bool:
    return re.search(r"\bCASE\s+WHEN\b", sql, re.IGNORECASE) is not None

def contains_subquery(sql: str) -> bool:
    parsed = sqlparse.parse(sql)[0]

    def recurse(token):
        # Buscamos paréntesis que contengan SELECT
        if isinstance(token, Parenthesis):
            for subtoken in token.tokens:
                if subtoken.ttype is DML and subtoken.value.upper() == "SELECT":
                    return True

        if hasattr(token, "tokens"):
            for subtoken in token.tokens:
                if recurse(subtoken):
                    return True

        return False

    return recurse(parsed)

def contains_select_star(sql: str) -> bool:
    """
    Detecta SELECT * ignorando espacios y mayúsculas.
    """
    pattern = r"select\s+\*"
    return re.search(pattern, sql, re.IGNORECASE) is not None

def extract_aggregates(sql: str) -> list:
    parsed = sqlparse.parse(sql)[0]
    aggregates = []

    def recurse(token):
        if isinstance(token, Function):
            name = token.get_name()
            if name and name.upper() in AGGREGATE_FUNCTIONS:
                aggregates.append(token)

        if hasattr(token, "tokens"):
            for subtoken in token.tokens:
                recurse(subtoken)

    recurse(parsed)
    return aggregates

def extract_group_by_columns(sql: str) -> list:
    parsed = sqlparse.parse(sql)[0]
    group_by_cols = []
    group_by_seen = False

    for token in parsed.tokens:
        if token.ttype is Keyword and token.value.upper() == "GROUP BY":
            group_by_seen = True
            continue

        if group_by_seen:
            if isinstance(token, IdentifierList):
                for identifier in token.get_identifiers():
                    group_by_cols.append(identifier.value)
                break

            elif isinstance(token, Identifier):
                group_by_cols.append(token.value)
                break

    return group_by_cols

def extract_non_aggregated_select_columns(sql: str) -> list:
    parsed = sqlparse.parse(sql)[0]
    columns = []
    select_seen = False

    def recurse(token):
        if isinstance(token, Function):
            return  # ignoramos funciones agregadas

        if isinstance(token, Identifier):
            if "." in token.value:
                columns.append(token.value)

        if isinstance(token, IdentifierList):
            for identifier in token.get_identifiers():
                recurse(identifier)

        if hasattr(token, "tokens"):
            for subtoken in token.tokens:
                recurse(subtoken)

    for token in parsed.tokens:
        if token.ttype is DML and token.value.upper() == "SELECT":
            select_seen = True
            continue

        if select_seen:
            if token.ttype is Keyword and token.value.upper() == "FROM":
                break
            recurse(token)

    return list(dict.fromkeys(columns))

def validate_group_by(sql: str, schema: dict) -> list:
    errors = []

    aggregates = extract_aggregates(sql)
    select_cols = extract_non_aggregated_select_columns(sql)
    group_by_cols = extract_group_by_columns(sql)

    aliases = extract_aliases(sql)

    # 🔑 CASO 1: solo agregados → SIEMPRE válido
    if aggregates and not select_cols:
        return errors

    # 🔑 CASO 2: agregados + columnas libres → GROUP BY obligatorio
    if aggregates and select_cols:
        if not group_by_cols:
            errors.append(
                "Query uses aggregate functions with non-aggregated columns but has no GROUP BY clause."
            )
            return errors

        resolved_group_by = set()
        for col in group_by_cols:
            table, column = resolve_column(col, aliases)
            resolved_group_by.add((table, column))

        for col in select_cols:
            table, column = resolve_column(col, aliases)
            if (table, column) not in resolved_group_by:
                errors.append(
                    f"Column `{col}` must appear in GROUP BY or be used in an aggregate function."
                )
    aliased_tables = set(aliases.values())

    for col in group_by_cols:
        table, column = col.split(".", 1)

        # Si la tabla tiene alias, no se permite usar el nombre real
        if table in aliased_tables:
            errors.append(
                f"Table '{table}' is aliased in the query. "
                f"Use its alias instead in GROUP BY (`{col}`)."
            )
            return errors
    # 🔑 CASO 3: sin agregados → nada que validar aquí
    return errors

def extract_aliases(sql: str) -> dict:
    parsed = sqlparse.parse(sql)[0]
    aliases = {}

    from_seen = False

    for token in parsed.tokens:
        if token.ttype is Keyword and token.value.upper() in ("FROM", "JOIN"):
            from_seen = True
            continue

        if from_seen:
            if isinstance(token, Identifier):
                real_name = token.get_real_name()
                alias = token.get_alias()
                if alias:
                    aliases[alias] = real_name
                from_seen = False

            elif isinstance(token, IdentifierList):
                for identifier in token.get_identifiers():
                    real_name = identifier.get_real_name()
                    alias = identifier.get_alias()
                    if alias:
                        aliases[alias] = real_name
                from_seen = False
    return aliases

def validate_aliases(sql: str, schema: dict) -> list:
    errors = []
    aliases = extract_aliases(sql)

    # 1️⃣ Alias duplicados (mismo alias, distintas tablas)
    seen = {}
    for alias, table in aliases.items():
        if alias in seen and seen[alias] != table:
            errors.append(
                f"Alias '{alias}' is used for multiple tables: "
                f"{seen[alias]} and {table}"
            )
        seen[alias] = table

    # 2️⃣ Alias que coincide con nombre de tabla
    for alias in aliases:
        if alias in schema:
            errors.append(
                f"Alias '{alias}' conflicts with table name '{alias}'"
            )

    return errors

def resolve_column(column: str, aliases: dict) -> tuple:
    """
    Convierte alias.col o tabla.col en (tabla, col)
    """
    table, col = column.split(".", 1)

    if table in aliases:
        return aliases[table], col

    return table, col

def extract_columns(sql: str) -> list:
    parsed = sqlparse.parse(sql)[0]
    columns = set()

    def recurse(token):
        # Caso: identificador tipo tabla.columna
        if isinstance(token, Identifier):
            value = token.value

            # Eliminar alias si existe (AS xxx)
            value = re.split(r"\s+AS\s+", value, flags=re.IGNORECASE)[0]

            if "." in value:
                columns.add(value.strip())

        # Caso: función (COUNT, SUM, etc.)
        elif isinstance(token, Function):
            for subtoken in token.tokens:
                recurse(subtoken)

        elif isinstance(token, IdentifierList):
            for identifier in token.get_identifiers():
                recurse(identifier)

        elif hasattr(token, "tokens"):
            for subtoken in token.tokens:
                recurse(subtoken)

    recurse(parsed)
    return list(columns)

def validate_columns(sql: str, schema: dict) -> list:
    errors = []
    columns = extract_columns(sql)
    aliases = extract_aliases(sql)

    for col in columns:
        raw = col.strip()

        # Caso COUNT(*)
        if raw.upper() == "COUNT(*)":
            continue

        # Detectar funciones agregadas
        match = re.match(
            r"^(COUNT|SUM|AVG|MIN|MAX)\((.+)\)$",
            raw,
            re.IGNORECASE
        )

        if match:
            inner = match.group(2).strip()

            # Quitar DISTINCT
            if inner.upper().startswith("DISTINCT"):
                inner = inner[len("DISTINCT"):].strip()

            # ❌ Bloquear expresiones aritméticas
            if any(op in inner for op in ["+", "-", "*", "/"]):
                errors.append(
                    f"Arithmetic expressions inside aggregate functions are not allowed: `{col}`"
                )
                continue

            # Ahora inner DEBE ser tabla.columna
            raw = inner

        # Validación normal tabla.columna
        if "." not in raw:
            errors.append(
                f"Invalid column reference `{col}`. Only table.column or aggregate functions are allowed."
            )
            continue

        table, column = resolve_column(raw, aliases)

        if table not in schema:
            errors.append(
                f"Unknown table '{table}' in column reference `{col}`"
            )
            continue

        if column not in schema[table]:
            errors.append(
                f"Unknown column '{column}' in table '{table}' at: `{col}`"
            )


    return errors

def normalize_relation(from_table, from_column, to_table, to_column):
    """
    Devuelve una tupla ordenada para comparar relaciones
    sin importar el sentido del JOIN.
    """
    return tuple(sorted([
        (from_table, from_column),
        (to_table, to_column)
    ]))

def get_allowed_relations(relations: list) -> set:
    allowed = set()

    for rel in relations:
        key = normalize_relation(
            rel["from_table"],
            rel["from_column"],
            rel["to_table"],
            rel["to_column"]
        )
        allowed.add(key)

    return allowed

def extract_joins(sql: str) -> list:
    parsed = sqlparse.parse(sql)[0]
    joins = []

    for token in parsed.tokens:
        if isinstance(token, Comparison):
            left = token.left.value
            right = token.right.value

            if "." not in left or "." not in right:
                continue

            left_table, left_col = left.split(".")
            right_table, right_col = right.split(".")

            joins.append((
                left_table.strip(),
                left_col.strip(),
                right_table.strip(),
                right_col.strip()
            ))

    return joins

def validate_joins(sql: str, relations: list) -> list:
    errors = []

    allowed = get_allowed_relations(relations)
    joins = extract_joins(sql)

    aliases = extract_aliases(sql)

    for join in joins:
        left_table, left_col, right_table, right_col = join

        left_table, left_col = resolve_column(
            f"{left_table}.{left_col}", aliases
        )
        right_table, right_col = resolve_column(
            f"{right_table}.{right_col}", aliases
        )

        key = normalize_relation(
            left_table, left_col,
            right_table, right_col
        )

        if key not in allowed:
            errors.append(
                f"Invalid JOIN between {left_table}.{left_col} and {right_table}.{right_col}"
            )

    return errors

def is_select_query(sql: str) -> bool:
    parsed = sqlparse.parse(sql)
    if not parsed:
        return False

    stmt = parsed[0]
    for token in stmt.tokens:
        if token.ttype is DML:
            return token.value.upper() == "SELECT"

    return False

def extract_tables(sql: str) -> set:
    parsed = sqlparse.parse(sql)[0]
    tables = set()

    from_seen = False

    for token in parsed.tokens:
        # Detectamos FROM o JOIN
        if token.ttype is Keyword and token.value.upper() in ("FROM", "JOIN"):
            from_seen = True
            continue

        if from_seen:
            if isinstance(token, Identifier):
                tables.add(token.get_real_name())
                from_seen = False

            elif isinstance(token, IdentifierList):
                for identifier in token.get_identifiers():
                    tables.add(identifier.get_real_name())
                from_seen = False

    return tables

def validate_tables(sql: str, schema: dict) -> list:
    errors = []
    tables = extract_tables(sql)

    for table in tables:
        if table not in schema:
            errors.append(f"Unknown table used: {table}")

    return errors

def validate_sql(sql: str) -> dict:
    result = {
        "valid": True,
        "errors": []
    }

    if not is_select_query(sql):
        return {
            "valid": False,
            "errors": ["Only SELECT queries are allowed."]
        }

    if contains_select_star(sql):
        return {
            "valid": False,
            "errors": ["SELECT * is not allowed. Please specify columns explicitly."]
        }

    if contains_case_when(sql):
        return {
            "valid": False,
            "errors": ["CASE WHEN expressions are not allowed in this version."]
        }

    if contains_subquery(sql):
        return {
            "valid": False,
            "errors": [
                "Subqueries are not allowed in this version. "
                "Please rewrite the query using JOINs instead."
            ]
        }

    schema = get_database_schema()
    relations = get_relations()

    table_errors = validate_tables(sql, schema)
    join_errors = validate_joins(sql, relations)
    column_errors = validate_columns(sql, schema)
    alias_errors = validate_aliases(sql, schema)
    group_by_errors = validate_group_by(sql, schema)

    if table_errors or alias_errors or join_errors  or column_errors or group_by_errors:
        result["valid"] = False
        result["errors"].extend(table_errors + join_errors + column_errors + alias_errors + group_by_errors)

    return result

if __name__ == "__main__":

    tests = {
        # ✅ Agregados válidos
        "count_star_ok": """
SELECT COUNT(*) FROM Partidos;
        """,

        "count_column_ok": """
SELECT COUNT(Partidos.idPartido) FROM Partidos;
        """,

        "count_distinct_ok": """
SELECT COUNT(DISTINCT Partidos.idPartido) FROM Partidos;
        """,

        "sum_ok": """
SELECT SUM(Partidos.GolesLocal) FROM Partidos;
        """,

        "group_by_ok": """
SELECT Campos.NombreCampo, COUNT(Partidos.idPartido)
FROM Partidos
JOIN Campos ON Partidos.idCampo = Campos.idCampo
GROUP BY Campos.NombreCampo;
        """,

        # ❌ Casos que deben fallar
        "sum_expression_bad": """
SELECT SUM(GolesLocal + GolesVisitante) FROM Partidos;
        """,

        "case_when_bad": """
SELECT CASE WHEN GolesLocal > 0 THEN 1 ELSE 0 END FROM Partidos;
        """,

        "select_star_bad": """
SELECT * FROM Partidos;
        """,

        "invalid_column_bad": """
SELECT Partidos.GolesCasa FROM Partidos;
        """,

        "invalid_join_bad": """
SELECT Partidos.idPartido
FROM Partidos
JOIN Jugadores ON Partidos.idPartido = Jugadores.idJugador;
        """,
    }

    for name, sql in tests.items():
        print(f"\n=== TEST: {name} ===")
        print(sql.strip())
        result = validate_sql(sql)
        print(result)
